import base64, csv, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from curl_cffi import requests
sys.path.insert(0, os.path.expanduser('~/.claude/skills/efficiency'))
import backoff

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
KEYS = os.path.expanduser('~/.config/ebay_keys')
MAX_TOTAL = float(os.environ.get('MAX_TOTAL', '100'))
ZIP = os.environ.get('EBAY_ZIP', '02139')
API = 'https://api.ebay.com/buy/browse/v1/item_summary/search'
PAGE = 200
PAGES = 5
LOOKUPS = int(os.environ.get('LOOKUPS', '250'))


def token():
    app, cert = [l.strip() for l in open(KEYS) if l.strip()][:2]
    r = requests.post('https://api.ebay.com/identity/v1/oauth2/token',
                      headers={'Authorization': 'Basic ' + base64.b64encode(('%s:%s' % (app, cert)).encode()).decode(),
                               'Content-Type': 'application/x-www-form-urlencoded'},
                      data='grant_type=client_credentials&scope=https%3A%2F%2Fapi.ebay.com%2Foauth%2Fapi_scope', timeout=30)
    for _ in range(40):
        if r.status_code == 200:
            backoff.ok('ebay_oauth')
            return r.json()['access_token']
        backoff.wait('ebay_oauth')
        r = requests.post(r.url, headers=r.request.headers, data='grant_type=client_credentials&scope=https%3A%2F%2Fapi.ebay.com%2Foauth%2Fapi_scope', timeout=30)
    r.raise_for_status()


def search(tok, q, cats):
    h = {'Authorization': 'Bearer ' + tok, 'X-EBAY-C-MARKETPLACE-ID': 'EBAY_US',
         'X-EBAY-C-ENDUSERCTX': 'contextualLocation=country%3DUS%2Czip%3D' + ZIP}
    out = []
    for i in range(PAGES):
        params = {'q': q, 'category_ids': cats, 'limit': PAGE, 'offset': i * PAGE, 'sort': 'price',
                  'filter': 'price:[..%d],priceCurrency:USD,deliveryCountry:US,buyingOptions:{FIXED_PRICE|AUCTION|BEST_OFFER}' % MAX_TOTAL,
                  'fieldgroups': 'EXTENDED'}
        for attempt in range(5):
            r = requests.get(API, headers=h, params=params, timeout=40)
            if r.status_code in (429, 500, 502, 503):
                backoff.wait('ebay_browse')
                continue
            backoff.ok('ebay_browse')
            break
        r.raise_for_status()
        j = r.json()
        items = j.get('itemSummaries', [])
        for it in items:
            it['_query'] = q
        out += items
        if len(items) < PAGE or (i + 1) * PAGE >= j.get('total', 0):
            break
    return out


def ship(it):
    c = [float(o['shippingCost']['value']) for o in it.get('shippingOptions', []) if o.get('shippingCost')]
    return min(c) if c else None


def fill_ship(tok, rows):
    h = {'Authorization': 'Bearer ' + tok, 'X-EBAY-C-MARKETPLACE-ID': 'EBAY_US',
         'X-EBAY-C-ENDUSERCTX': 'contextualLocation=country%3DUS%2Czip%3D' + ZIP}
    path = os.path.join(ROOT, 'output', 'ship_cache.json')
    cache = json.load(open(path)) if os.path.exists(path) else {}
    need = [r['id'] for r in sorted(rows, key=lambda r: r['price']) if r['ship'] is None and r['id'] not in cache][:LOOKUPS]

    def one(iid):
        for attempt in range(5):
            r = requests.get('https://api.ebay.com/buy/browse/v1/item/' + iid, headers=h, params={'fieldgroups': 'COMPACT'}, timeout=40)
            if r.status_code in (429, 500, 502, 503):
                backoff.wait('ebay_browse')
                continue
            backoff.ok('ebay_browse')
            break
        return iid, (ship(r.json()) if r.status_code == 200 else None)
    with ThreadPoolExecutor(8) as ex:
        for iid, v in ex.map(one, need):
            if v is not None:
                cache[iid] = v
    json.dump(cache, open(path, 'w'))
    for r in rows:
        if r['ship'] is None and cache.get(r['id']) is not None:
            r['ship'] = cache[r['id']]
            r['total'] = r['price'] + r['ship']
            r['ship_known'] = True
    return len(need)


def main():
    tok = token()
    qs = list(csv.DictReader(open(os.path.join(ROOT, 'input', 'queries.tsv')), delimiter='\t'))
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda r: search(tok, r['query'], r['category_ids']), qs))
    seen, rows = {}, []
    for items in res:
        for it in items:
            iid = it.get('itemId')
            if not iid or iid in seen:
                if iid in seen:
                    seen[iid]['queries'].append(it['_query'])
                continue
            price = float((it.get('price') or it.get('currentBidPrice') or {}).get('value', 'nan'))
            s = ship(it)
            row = {'id': iid, 'title': it.get('title', ''), 'price': price, 'ship': s,
                   'total': price + (s or 0), 'ship_known': s is not None,
                   'condition': it.get('condition'), 'condition_id': it.get('conditionId'),
                   'buying': '/'.join(it.get('buyingOptions', [])), 'bids': it.get('bidCount'),
                   'end': it.get('itemEndDate'), 'url': it.get('itemWebUrl'),
                   'img': (it.get('thumbnailImages') or [it.get('image') or {}])[0].get('imageUrl'),
                   'loc': ', '.join(x for x in [(it.get('itemLocation') or {}).get('city'), (it.get('itemLocation') or {}).get('stateOrProvince')] if x),
                   'seller': (it.get('seller') or {}).get('username'), 'feedback': (it.get('seller') or {}).get('feedbackPercentage'),
                   'desc': it.get('shortDescription', ''), 'category': ((it.get('categories') or [{}])[0]).get('categoryName'),
                   'queries': [it['_query']]}
            seen[iid] = row
            rows.append(row)
    rows = [r for r in rows if r['total'] == r['total'] and r['total'] <= MAX_TOTAL]
    looked = fill_ship(tok, rows)
    rows = [r for r in rows if r['total'] <= MAX_TOTAL]
    print('%d delivery lookups, %d of %d listings with delivery known' % (looked, sum(r['ship_known'] for r in rows), len(rows)))
    out = os.path.join(ROOT, 'output', 'listings.json')
    json.dump({'pulled': time.strftime('%Y-%m-%d %H:%M %Z'), 'max_total': MAX_TOTAL, 'zip': ZIP, 'rows': rows}, open(out, 'w'))
    print('%d queries, %d listings at or under $%d with delivery' % (len(qs), len(rows), MAX_TOTAL))


if __name__ == '__main__':
    main()

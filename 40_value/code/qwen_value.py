import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.expanduser('~/.claude/skills/efficiency'))
import qwen_farm

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, '40_value', 'output', 'values.json')
GROUP = 25
WORKERS = int(os.environ.get('WORKERS', '96'))

SYSTEM = ('You appraise used computer hardware listed on eBay in the United States in December 2026. For each listing, give the fair '
          'market value in US dollars of everything the listing includes (the whole lot, all units), assuming free delivery: what the '
          'items resell for on eBay when sold, not the asking price. Value what is included, as described: deduct for missing RAM, '
          'storage, power adapters, or damage; value a for-parts or untested listing at parts value; value a BIOS-locked machine at parts '
          'value. Reply with JSON only: {"ID": [value, "reason of at most 12 words"], ...} with one key for each listing ID given.')


def prompt(rows):
    return '\n'.join('ID %s | %s | condition: %s | asking $%.2f%s | %s' % (
        r['id'], r['title'], r.get('condition') or '?', r['price'], ' + $%.2f delivery' % r['ship'] if r.get('ship') else '',
        (r.get('desc') or '')[:200].replace('\n', ' ')) for r in rows)


def value(rows):
    for attempt in range(4):
        got = value_once(rows)
        if got:
            return got
    return {}


def value_once(rows):
    try:
        t = qwen_farm.ask(prompt(rows), system=SYSTEM, effort='low', max_tokens=8000)
        t = t if isinstance(t, str) else t.get('text', '')
        m = re.search(r'\{.*\}', t, re.S)
        d = json.loads(m.group(0)) if m else {}
        return {k: {'v': float(v[0]), 'why': str(v[1])[:120]} for k, v in d.items() if isinstance(v, list) and len(v) >= 1 and isinstance(v[0], (int, float))}
    except Exception as e:
        print('group failed:', str(e)[:200], flush=True)
        return {}


def main():
    rows = json.load(open(os.path.join(ROOT, '20_listings', 'output', 'listings.json')))['rows']
    keep = {r['id'] for r in json.load(open(os.path.join(ROOT, 'docs', 'data.json')))['rows']}
    have = json.load(open(OUT)) if os.path.exists(OUT) else {}
    todo = [r for r in rows if r['id'] in keep and r['id'] not in have]
    groups = [todo[i:i + GROUP] for i in range(0, len(todo), GROUP)]
    print('%d listings to value in %d groups' % (len(todo), len(groups)), flush=True)
    done = 0
    with ThreadPoolExecutor(WORKERS) as ex:
        for got in ex.map(value, groups):
            have.update(got)
            done += 1
            if done % 50 == 0:
                json.dump(have, open(OUT, 'w'))
                print('%d of %d groups, %d values' % (done, len(groups), len(have)), flush=True)
    json.dump(have, open(OUT, 'w'))
    print('%d values saved' % len(have))


if __name__ == '__main__':
    main()

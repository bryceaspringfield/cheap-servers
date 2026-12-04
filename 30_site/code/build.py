import re
import csv, json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, '00_common', 'code'))
import specs

PM = json.load(open(os.path.join(ROOT, '10_benchmarks', 'output', 'passmark.json')))
CPU = PM['index']['cpu']
VP = os.path.join(ROOT, '40_value', 'output', 'values.json')
LIVE_RE = re.compile(r'\b\d{3}-\d{3}-\d{4}-LS\b')
LIVE = {r['seller'].lower() for r in csv.DictReader(open(os.path.join(ROOT, '20_listings', 'input', 'live_sellers.tsv')), delimiter='\t')}
VAL = json.load(open(VP)) if os.path.exists(VP) else {}
BARE = {}
for _k in CPU:
    BARE.setdefault(_k.split(' ', 1)[-1], _k) if ' ' in _k else None
GPU = PM['index']['gpu']
IGPU = {}
for name, d in PM['raw']['gpu'].items():
    k = specs.igpu_key(name)
    if k and d['score'] > IGPU.get(k, {'score': 0})['score']:
        IGPU[k] = dict(d, name=name)
FIXED = [(re.compile(r['pattern'], re.I), r) for r in csv.DictReader(open(os.path.join(ROOT, '20_listings', 'input', 'fixed_specs.tsv')), delimiter='\t')]
RAM_TAG = {'4': 'Raspberry Pi 4', '5': 'Raspberry Pi 5'}


def row(r):
    p = specs.parse(r['title'], r.get('desc', ''))
    t = r['title']
    console = re.search(r'\bconsoles?\b', t, re.I) or specs.NO_RAM.search(t) or specs.NO_STORE.search(t)
    spec = p['ram_gb'] or p['storage_gb']
    if not console and specs.ACC.search(t) and not specs.cpu_key(t) and not spec:
        return None
    if not console and specs.COMPAT.search(t):
        return None
    if not (specs.MACHINE.search(t) or (specs.cpu_key(t) and spec)):
        return None
    if specs.CPU_ONLY.search(t) and not spec and not specs.MODEL.search(t):
        return None
    cpu = next((CPU[k] for k in (p['cpu_key'], BARE.get(p['cpu_key']), p['cpu_key'] + 'm', p['cpu_key'] + 'u', p['cpu_key'] + 'qm') if k in CPU), None) if p['cpu_key'] else None
    if not cpu and p['cpu_key'] and specs.BARE_LOW.fullmatch(p['cpu_key']):
        p['cpu_key'] = None
    gpu = GPU.get(p['gpu_key']) if p['gpu_key'] else None
    ig = IGPU.get(p['igpu']) if p['igpu'] else None
    note = ''
    for rx, f in FIXED:
        if rx.search(r['title']):
            if f['ram_gb'] and p['ram_gb'] is None:
                p['ram_gb'] = float(f['ram_gb'])
            if f['storage_gb'] and p['storage_gb'] is None:
                p['storage_gb'] = float(f['storage_gb'])
            note = f['note'] or ''
            break
    g = gpu or ig
    return {'id': r['id'], 't': r['title'], 'u': r['url'], 'img': r.get('img'), 'p': round(r['price'], 2), 's': r['ship'],
            'tot': round(r['total'], 2), 'sk': r['ship_known'], 'c': r.get('condition') or '', 'b': r.get('buying', ''), 'bids': r.get('bids'),
            'end': r.get('end'), 'loc': r.get('loc', ''), 'fb': r.get('feedback'), 'sl': r.get('seller') or '', 'qv': (VAL.get(r['id']) or {}).get('v'), 'qw': (VAL.get(r['id']) or {}).get('why', ''),
            'cpu': (('2 × ' if p['sockets'] == 2 else '') + cpu['name']) if cpu else (p['cpu_key'] or ''), 'cs': cpu['score'] * p['sockets'] if cpu else None,
            'cores': cpu['cores'] * p['sockets'] if cpu and cpu['cores'] else None, 'tdp': cpu['tdp'] if cpu else None, 'st': cpu['thread'] if cpu else None,
            'gpu': g['name'] if g else (p['gpu_key'] or ''), 'gs': g['score'] if g else None, 'dg': bool(gpu),
            'ram': p['ram_gb'], 'sto': p['storage_gb'], 'stk': p['storage_kind'] or '', 'q': p['qty'], 'f': p['form'], 'br': p['brand'],
            'parts': (p['parts'] or r.get('condition_id') == '7000') and not (r.get('condition_id') == '7000' and not p['parts'] and p['tested']), 'pt': r.get('condition_id') == '7000' and not p['parts'] and p['tested'], 'lock': p['locked'], 'n': note}


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '20_listings', 'output', 'listings.json')
    L = json.load(open(src))
    LIVE.update((r.get('seller') or '').lower() for r in L['rows'] if LIVE_RE.search(r['title']))
    rows = [x for x in map(row, L['rows']) if x]
    for x in rows:
        x['live'] = x['sl'].lower() in LIVE
    out = os.path.join(ROOT, 'docs')
    json.dump({'pulled': L['pulled'], 'max': L['max_total'], 'zip': L.get('zip'), 'rows': rows}, open(os.path.join(out, 'data.json'), 'w'), separators=(',', ':'))
    n = len(rows)
    k = lambda f: sum(1 for x in rows if x[f] is not None)
    print('%d rows; cpu score %d, gpu score %d, ram %d, storage %d' % (n, k('cs'), k('gs'), k('ram'), k('sto')))


if __name__ == '__main__':
    main()

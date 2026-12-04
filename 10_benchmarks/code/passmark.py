import html, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from curl_cffi import requests
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '00_common', 'code'))
import specs

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'output')
SRC = {'cpu': 'https://www.cpubenchmark.net', 'gpu': 'https://www.videocardbenchmark.net'}
NUM = lambda v: int(str(v).replace(',', '')) if str(v).replace(',', '').isdigit() else None


def pull(kind):
    base = SRC[kind]
    s = requests.Session(impersonate='chrome')
    s.get(base + '/%s_mega_page.html' % kind.upper(), timeout=60)
    j = s.get(base + '/data/', headers={'X-Requested-With': 'XMLHttpRequest', 'Referer': base + '/%s_mega_page.html' % kind.upper()}, timeout=90).json()
    rows = {}
    for d in j['data']:
        score = NUM(d.get('cpumark') if kind == 'cpu' else d.get('g3d'))
        n = NUM(d.get('cpuCount')) or 1
        if score and n > 1:
            score = round(score / n)
        if score:
            rows[html.unescape(d['name']).strip()] = {'score': score, 'tdp': NUM(str(d.get('tdp', '')).split('.')[0]), 'cores': NUM(d.get('cores')), 'thread': NUM(d.get('thread'))}
    if len(rows) < 1000:
        raise SystemExit('%s: only %d rows' % (kind, len(rows)))
    return kind, rows


def main():
    os.makedirs(OUT, exist_ok=True)
    got = dict(ThreadPoolExecutor(2).map(pull, SRC))
    idx = {'cpu': {}, 'gpu': {}}
    for kind, keyf in (('cpu', specs.cpu_key), ('gpu', specs.gpu_key)):
        for name, d in got[kind].items():
            k = keyf(name)
            if k and 'mobile' not in name.lower() and d['score'] > idx[kind].get(k, {'score': 0})['score']:
                idx[kind][k] = dict(d, name=name)
    json.dump({'raw': got, 'index': idx}, open(os.path.join(OUT, 'passmark.json'), 'w'))
    print('cpu %d rows, %d keys; gpu %d rows, %d keys' % (len(got['cpu']), len(idx['cpu']), len(got['gpu']), len(idx['gpu'])))


if __name__ == '__main__':
    main()

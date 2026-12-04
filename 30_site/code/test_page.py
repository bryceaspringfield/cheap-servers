import asyncio, functools, os, sys, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.async_api import async_playwright
DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs')
OUT = sys.argv[1]


async def main():
    srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(SimpleHTTPRequestHandler, directory=DOCS))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1400, 'height': 1000})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:%d/' % srv.server_port)
        await pg.wait_for_selector('#tb tr')
        res = {}
        res['default'] = await pg.inner_text('#stats')
        res['top'] = await pg.eval_on_selector_all('#tb tr', 'rs => rs.slice(0,3).map(r => r.cells[1].innerText.split("\\n")[0] + " | " + r.cells[7].innerText)')
        for v in ['cpu', 'ram', 'eff', 'tot']:
            await pg.select_option('#rank', v)
            res[v] = await pg.eval_on_selector('#tb tr', 'r => r.cells[1].innerText.split("\\n")[0] + " | " + r.cells[2].innerText.split("\\n")[0] + " | " + r.cells[7].innerText')
        await pg.fill('#minram', '16')
        res['ram16'] = await pg.inner_text('#stats')
        await pg.fill('#minram', '0')
        await pg.uncheck('#fill')
        res['nofill'] = await pg.inner_text('#stats')
        await pg.check('#fill')
        await pg.fill('#q', 'optiplex')
        res['q'] = await pg.inner_text('#stats')
        await pg.fill('#q', '')
        await pg.click('#hd th[data-k="cs"]')
        res['sortcpu'] = await pg.eval_on_selector('#tb tr', 'r => r.cells[3].innerText.split("\\n")[0]')
        await pg.screenshot(path=os.path.join(OUT, 'page.png'), full_page=True)
        await b.close()
    for k, v in res.items():
        print(k, '=>', v)
    print('errors', errs)


asyncio.run(main())

"""Render-check the page with Playwright, served at its real address by request routing from the local folder.
Usage: python3 qa_page.py OUTDIR [desk|mobile|all]"""
import json, mimetypes, os, sys, time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/scratch/geography-of-genius/shots"
os.makedirs(OUT, exist_ok=True)
SITE = "https://maps.tristanhotham.com/geography-of-genius/"


def route(r):
    u = r.request.url.split("?")[0].split("#")[0]
    rel = u[len(SITE):] or "index.html"
    p = os.path.join(ROOT, rel)
    if os.path.isfile(p):
        r.fulfill(path=p, content_type=mimetypes.guess_type(p)[0] or "application/octet-stream")
    else:
        r.fulfill(status=404, body="not found")


def run(width, height, name, steps):
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        page = b.new_context(viewport={"width": width, "height": height}).new_page()
        logs = []
        page.on("console", lambda m: logs.append((m.type, m.text)) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: logs.append(("pageerror", str(e))))
        page.route(SITE + "**", route)
        page.route("https://maps.tristanhotham.com/assets/**", lambda r: r.fulfill(status=200, body="", content_type="text/javascript"))
        page.goto(SITE, wait_until="domcontentloaded", timeout=90000)
        page.wait_for_function("window.__map && window.__map.getSource && window.__map.getSource('hex')", timeout=120000)
        page.wait_for_timeout(7000)
        for i, (desc, js, wait) in enumerate(steps):
            if js:
                page.evaluate(js)
            page.wait_for_timeout(wait)
            page.locator("#mapwrap").screenshot(path=os.path.join(OUT, "%s_%02d_%s.png" % (name, i, desc)))
            print(" step", desc, time.strftime("%X"), flush=True)
        print(name, "scrollWidth", page.evaluate("document.documentElement.scrollWidth"), "of", width)
        page.screenshot(path=os.path.join(OUT, "%s_full.png" % name), full_page=True)
        print(name, "console:", json.dumps(logs[:12], indent=0)[:2500])
        b.close()


if __name__ == "__main__":
    steps = [("start", None, 2000),
             ("europe", "window.__map.jumpTo({center:[10,50],zoom:4.2})", 4000),
             ("card_town", "openCard('t', DATA_ID('Weimar'), false)", 1500),
             ("compare", "addCompare(); openCard('t', DATA_ID('Lund'), false); addCompare()", 1500),
             ("p1700_com", "closeCard(); document.querySelector('#fieldseg button[data-f=c]').click(); setP(4)", 3000),
             ("count", "document.querySelector('#metseg button[data-m=count]').click(); window.__map.jumpTo({center:[0,30],zoom:1.6})", 4000),
             ("z10", "document.querySelector('#metseg button[data-m=rate]').click(); document.querySelector('#fieldseg button[data-f=a]').click(); setP(8); window.__map.jumpTo({center:[11.33,50.98],zoom:10})", 5000),
             ("search", "window.__map.jumpTo({center:[10,50],zoom:4}); document.getElementById('ctrl').open=true; const q=document.getElementById('q'); q.value='Uppsala'; q.dispatchEvent(new Event('input')); setTimeout(()=>document.querySelector('#sug li').click(),300)", 5000)]
    pre = "window.DATA_ID=n=>{return null};"
    for i, s in enumerate(steps):
        if s[1] and "DATA_ID" in s[1]:
            steps[i] = (s[0], s[1].replace("DATA_ID('Weimar')", "'B2167'").replace("DATA_ID('Lund')", "'B1108'"), s[2])
    which = sys.argv[2] if len(sys.argv) > 2 else "all"
    if which in ("all", "desk"):
        run(1280, 800, "d1280", steps)
    if which in ("all", "mobile"):
        run(390, 844, "m390", [steps[i] for i in (0, 2, 5, 7)] + [("layers", "closeCard(); document.getElementById('ctrl').open=true", 1500)])

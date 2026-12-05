"""Manual responsive check: pip install playwright && python -m playwright install chromium; run backend+frontend first."""
from playwright.sync_api import sync_playwright
import time
B="http://127.0.0.1:5173"
with sync_playwright() as p:
    b=p.chromium.launch(args=["--no-proxy-server"]); pg=b.new_page()
    pg.goto(B+"/register"); pg.fill("#e",f"t{int(time.time())}@x.org"); pg.fill("#p","password123"); pg.click("main button.btn"); pg.wait_for_url("**/app")
    for w in (360,390,430,768,1024,1280,1440):
        pg.set_viewport_size({"width":w,"height":800})
        for path in ("","/learn","/work","/work/1","/cv","/interview","/grow","/profile"):
            pg.goto(B+"/app"+path); pg.wait_for_timeout(500)
            print(w,path or "/", "HSCROLL" if pg.evaluate("document.documentElement.scrollWidth>window.innerWidth") else "ok")
            pg.screenshot(path=f"shot-{w}-{(path or 'home').strip('/').replace('/','-')}.png")

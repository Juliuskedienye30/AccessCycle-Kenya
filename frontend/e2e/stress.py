import json
from playwright.sync_api import sync_playwright
B="http://127.0.0.1:5174"; API="http://127.0.0.1:5001"
JS=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'audit.py')).read().split('JS="""')[1].split('"""')[0]
paths=["/app","/app/learn","/app/learn/course/1","/app/learn/topic/1","/app/learn/exam/1","/app/work","/app/work/1","/app/cv","/app/interview","/app/profile"]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--no-proxy-server"]); pg=b.new_page(viewport={"width":360,"height":800})
    pg.goto(B+"/login"); pg.fill("#e","learner@demo.inua"); pg.fill("#p","demo-inua-2026"); pg.click("main button.btn"); pg.wait_for_timeout(1000)
    pg.evaluate("""async()=>{const t=localStorage.getItem('inua_token');await fetch('http://127.0.0.1:5001/api/accessibility',{method:'PUT',headers:{'Content-Type':'application/json',Authorization:'Bearer '+t},body:JSON.stringify({large_text:true,high_contrast:true})})}""")
    pg.reload(); pg.wait_for_timeout(900); bad=0
    for w in (360,390):
        pg.set_viewport_size({"width":w,"height":800})
        for path in paths:
            pg.goto(B+path); pg.wait_for_timeout(450); r=pg.evaluate(JS); real=[s for s in r["small"] if not s.startswith("Skip")]
            if r["hscroll"] or real or r["overflowing"]: bad+=1; print(w,path,"HSCROLL" if r["hscroll"] else "",real[:3],r["overflowing"][:3])
    print("large text + high contrast:",len(paths)*2,"checks,",bad,"with problems; root font:",pg.evaluate("getComputedStyle(document.documentElement).fontSize"))
    pg.goto(B+"/app/work"); pg.wait_for_timeout(600); pg.screenshot(path="large-text-contrast.png")

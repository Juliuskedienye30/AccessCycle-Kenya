import sys
from playwright.sync_api import sync_playwright
B="http://127.0.0.1:5174"
ROLES={"learner":("learner@demo.inua",["/app","/app/learn","/app/learn/course/1","/app/learn/topic/1","/app/learn/exam/1","/app/learn/certificate/1","/app/learn/1/1","/app/work","/app/work/1","/app/cv","/app/interview","/app/grow","/app/profile"]),
"employer":("employer@demo.inua",["/employer","/employer/jobs/new","/employer/jobs/15","/employer/candidates","/employer/company"]),
"admin":("admin@demo.inua",["/admin","/admin/users","/admin/employers","/admin/jobs","/admin/learning","/admin/reports"]),
"public":(None,["/","/how-it-works","/accessibility","/login","/register","/privacy","/contact","/forgot"])}
JS=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'audit.py')).read().split('JS="""')[1].split('"""')[0]
role=sys.argv[1]; widths=[int(w) for w in sys.argv[2].split(",")]; email,paths=ROLES[role]; problems=0; checked=0
with sync_playwright() as p:
    b=p.chromium.launch(args=["--no-proxy-server"]); pg=b.new_page(viewport={"width":1280,"height":900})
    if email:
        pg.goto(B+"/login"); pg.fill("#e",email); pg.fill("#p","demo-inua-2026"); pg.click("main button.btn"); pg.wait_for_timeout(1000)
    for w in widths:
        pg.set_viewport_size({"width":w,"height":900})
        for path in paths:
            pg.goto(B+path); pg.wait_for_timeout(450); r=pg.evaluate(JS); checked+=1
            small=[s for s in r["small"] if not s.startswith("Skip to content")]; n=r["smallCount"]-(r["smallCount"]-len(small) if False else 0)
            real=[s for s in r["small"] if not s.startswith("Skip")]
            if r["hscroll"] or real or r["overflowing"]:
                problems+=1; print(w,path,"HSCROLL" if r["hscroll"] else "", "small:",real[:4],"overflow:",r["overflowing"][:3])
print(f"{role}: {checked} page checks, {problems} with problems")

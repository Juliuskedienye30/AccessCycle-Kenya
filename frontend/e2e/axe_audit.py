"""WCAG rule check with axe-core on every kind of page. Needs backend + frontend running and demo data (flask --app run seed-demo).
Run from frontend/:  python e2e/axe_audit.py     Prints every violation; exit code 1 if any serious or critical one is found."""
import json, os, sys
from playwright.sync_api import sync_playwright

B = os.environ.get("SITE", "http://127.0.0.1:5174")
AXE = os.path.join(os.path.dirname(__file__), "..", "node_modules", "axe-core", "axe.min.js")
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]
PAGES = {
    "public": ["/", "/how-it-works", "/accessibility", "/login", "/register", "/forgot", "/privacy", "/contact", "/verify/not-a-code"],
    "learner@demo.inua": ["/app", "/app/learn", "/app/learn/course/1", "/app/learn/topic/1", "/app/learn/exam/1", "/app/learn/certificate/1", "/app/learn/1/1", "/app/work", "/app/work/1", "/app/work/15", "/app/cv", "/app/interview", "/app/grow", "/app/profile", "/app/welcome"],
    "employer@demo.inua": ["/employer", "/employer/jobs/new", "/employer/jobs/15", "/employer/candidates", "/employer/company"],
    "admin@demo.inua": ["/admin", "/admin/users", "/admin/employers", "/admin/jobs", "/admin/learning", "/admin/reports"],
}
serious = 0
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-proxy-server"])
    for who, paths in PAGES.items():
        page = browser.new_context(viewport={"width": 390, "height": 844}).new_page()
        if who != "public":
            page.goto(B + "/login"); page.fill("#e", who); page.fill("#p", "demo-inua-2026"); page.click("main button.btn"); page.wait_for_timeout(1000)
        for path in paths:
            page.goto(B + path); page.wait_for_timeout(600)
            page.add_script_tag(path=AXE)
            result = page.evaluate("async (tags) => await axe.run(document, {runOnly: {type: 'tag', values: tags}})", TAGS)
            for v in result["violations"]:
                if v["impact"] in ("serious", "critical"): serious += 1
                print(f"{path:28} {v['impact']:9} {v['id']:28} x{len(v['nodes'])}  {v['help'][:60]}  e.g. {v['nodes'][0]['target'][0][:50]}")
    print("pages checked:", sum(len(v) for v in PAGES.values()), "| serious or critical violations:", serious)
sys.exit(1 if serious else 0)

"""Measures text/background colour contrast on key pages in light, dark and high-contrast modes (WCAG AA: 4.5:1, or 3:1 for large text).
Needs the backend and frontend running and demo data: flask --app run seed-demo.  Run:  python contrast.py
It first checks that it can detect a deliberately bad colour, and refuses to report results if it cannot."""
import sys
from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:5174"
API = "http://127.0.0.1:5001"
JS = r"""() => {
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; };
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const bgOf = e => { for (let n = e; n; n = n.parentElement) { const cs = getComputedStyle(n); const c = parse(cs.backgroundColor); if (cs.backgroundImage !== 'none' && (!c || c.a < 0.95)) return null; if (c && c.a > 0.95) return c; } return {r: 255, g: 255, b: 255, a: 1}; };
  const out = [], seen = new Set();
  document.querySelectorAll('body *').forEach(e => {
    if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1)) return;
    const r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return;
    const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.opacity === '0') return;
    const fg = parse(cs.color), bg = bgOf(e); if (!fg || !bg) return;
    const L1 = lum(fg), L2 = lum(bg), ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
    const size = parseFloat(cs.fontSize), large = size >= 24 || (parseInt(cs.fontWeight) >= 700 && size >= 18.66);
    if (ratio < (large ? 3 : 4.5)) { const k = e.tagName + e.className + Math.round(ratio * 10); if (!seen.has(k)) { seen.add(k); out.push(e.tagName.toLowerCase() + '.' + String(e.className || '').slice(0, 18) + ' "' + e.innerText.trim().slice(0, 28) + '" ' + ratio.toFixed(2) + ':1'); } }
  });
  return out;
}"""
PUBLIC = ["/", "/how-it-works", "/login", "/register"]
APP = ["/app", "/app/work", "/app/work/1", "/app/learn/topic/1", "/app/learn/exam/1", "/app/profile", "/app/cv"]


def selftest(page):
    page.goto(B + "/")
    page.wait_for_timeout(400)
    page.evaluate("document.body.insertAdjacentHTML('beforeend','<p id=\"bad\" style=\"color:#bbbbbb;background:#ffffff\">deliberately low contrast text</p><p id=\"good\" style=\"color:#000;background:#fff\">good contrast text</p>')")
    found = page.evaluate(JS)
    if not any("deliberately" in x for x in found) or any("good contrast" in x for x in found):
        sys.exit("SELF-TEST FAILED: the contrast checker is not working, so its results cannot be trusted.")
    print("self-test passed: the checker flags bad colours and accepts good ones")


def set_high_contrast(page, on):
    page.evaluate("async (on) => { const t = localStorage.getItem('inua_token'); await fetch('%s/api/accessibility', {method: 'PUT', headers: {'Content-Type': 'application/json', Authorization: 'Bearer ' + t}, body: JSON.stringify({high_contrast: on})}); }" % API, on)


if __name__ == "__main__":
    total = failures = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-proxy-server"])
        for scheme in ("light", "dark"):
            page = browser.new_context(viewport={"width": 1280, "height": 900}, color_scheme=scheme).new_page()
            if scheme == "light":
                selftest(page)
            for path in PUBLIC:
                page.goto(B + path); page.wait_for_timeout(350); bad = page.evaluate(JS); total += 1
                if bad: failures += 1; print(scheme, path, bad[:5])
            page.goto(B + "/login"); page.fill("#e", "learner@demo.inua"); page.fill("#p", "demo-inua-2026"); page.click("main button.btn"); page.wait_for_timeout(900)
            for mode in ([False, True] if scheme == "light" else [False]):
                set_high_contrast(page, mode)
                for path in APP:
                    page.goto(B + path); page.wait_for_timeout(350); bad = page.evaluate(JS); total += 1
                    if bad: failures += 1; print(scheme, "high-contrast" if mode else "normal", path, bad[:5])
            set_high_contrast(page, False)
    print(f"contrast: {total} page-and-mode checks, {failures} with failures")

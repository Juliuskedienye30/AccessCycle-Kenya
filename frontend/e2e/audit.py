import sys, json
from playwright.sync_api import sync_playwright
B="http://127.0.0.1:5174"; paths=sys.argv[1].split(","); widths=[int(w) for w in sys.argv[2].split(",")]; shots=sys.argv[3] if len(sys.argv)>3 else ""
JS="""()=>{
 const vw=window.innerWidth; const small=[];
 document.querySelectorAll('a,button,input,select,textarea,summary,[role=button]').forEach(e=>{
   let r=e.getBoundingClientRect(); if(r.width===0||r.height===0) return; if((e.type==='radio'||e.type==='checkbox')&&e.closest('label')) r=e.closest('label').getBoundingClientRect(); const cs=getComputedStyle(e); if(cs.visibility==='hidden') return;
   if(e.closest('p,li,.note') && e.tagName==='A') return;   // inline text links are allowed to be small
   if(r.height<44||r.width<44) small.push((e.innerText||e.id||e.tagName).trim().slice(0,24)+' '+Math.round(r.width)+'x'+Math.round(r.height));
 });
 const over=[]; document.querySelectorAll('body *').forEach(e=>{const r=e.getBoundingClientRect(); if(r.right>vw+1&&r.width>0&&getComputedStyle(e).position!=='fixed') over.push(e.tagName.toLowerCase()+'.'+(e.className||'').toString().slice(0,20))});
 return {hscroll:document.documentElement.scrollWidth>vw, docW:document.documentElement.scrollWidth, small:small.slice(0,6), smallCount:small.length, overflowing:[...new Set(over)].slice(0,5)};
}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--no-proxy-server"])
    for w in widths:
        pg=b.new_page(viewport={"width":w,"height":900})
        for path in paths:
            pg.goto(B+path); pg.wait_for_timeout(500); r=pg.evaluate(JS)
            print(w, path, "HSCROLL" if r["hscroll"] else "ok", "| small targets:", r["smallCount"], r["small"][:3], "| overflow:", r["overflowing"])
            if shots: pg.screenshot(path=f"{shots}-{w}.png", full_page=True)

import re, os, json
from flask import Blueprint, request, jsonify, g
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db
from ..models import *
from ..security import auth, serializer
from ..services.matching import match, course_for, done_ids, job_dict, search_jobs
from ..services.cv import build_cv
from ..services.interview import eval_answer
from ..services.business import plan
from ..ai.provider import llm, vision, KW
from ..ai.prompts import SYS
bp = Blueprint("ai", __name__)

@bp.post("/api/ai/chat")
@auth()
def chat():
    from ..ai.orchestrator import handle
    t = str((request.get_json(silent=True) or {}).get("message", "")).strip()[:1000]
    if not t: return jsonify(error="Message is empty"), 400
    from ..ai.provider import configured
    from ..ai.limits import over_quota
    if over_quota(g.user):
        return jsonify(error="You have reached your daily AI limit"), 429
    u = g.user; hist = (request.get_json(silent=True) or {}).get("history")
    out, it = handle(u, t, hist if isinstance(hist, list) else None)
    db.session.add(Interaction(user_id=u.id, intent=it, used_llm=bool(out and out.get("mode") == "agent")))
    if out is None:
        db.session.commit(); return jsonify(error="INUA AI is temporarily unavailable. You can continue with learning and job tools.", intent=it), 503
    u.ctx = {**(u.ctx or {}), "goal": it}; db.session.commit(); return jsonify(out)

@bp.post("/api/ai/image")
@auth()
def image():
    import base64
    from ..ai.limits import over_quota
    from ..uploads import sanitize_image
    f=request.files.get("image"); 
    if not f: return jsonify(error="Choose an image"),400
    raw=f.read(4*1024*1024+1)
    if len(raw)>4*1024*1024: return jsonify(error="Image is larger than 4 MB"),413
    clean=sanitize_image(raw)
    if not clean: return jsonify(error="Use a valid PNG, JPEG or WebP image"),400
    if over_quota(g.user): return jsonify(error="You have reached your daily AI limit"),429
    raw,mime=clean
    text=vision(base64.b64encode(raw).decode(),mime,("Transcribe all text in this image exactly. Then give a 2 sentence plain-language summary. Do not add details that are not visible." + (" Also briefly describe any pictures, logos or layout for a blind reader." if (g.user.prefs or {}).get("image_description") else "")))
    if text is None:
        return jsonify(error="We could not analyze this image. Try again, or paste the job details manually."),503
    req=[k for k,v in KW.items() if any(w in text.lower() for w in v)]; have=[x for x in req if x in (g.user.skills or [])]; gap=[x for x in req if x not in have]
    c=course_for(gap[0]) if gap else None
    db.session.add(Interaction(user_id=g.user.id,intent="image",used_llm=True)); db.session.commit()
    return jsonify(extracted=text,requirements=req,matched=have,gap=gap,next=({"type":"learn","course_id":c.id,"course":c.title} if c else {"type":"prepare_cv"}))

@bp.post("/api/ai/assist")
@auth()
def assist():
    from ..ai.limits import over_quota
    d=request.get_json(silent=True) or {}; act=d.get("action"); txt=str(d.get("text",""))[:3000].strip()
    P={"summarize":"Summarize these study notes in concise, plain-language Markdown. Use a short heading and a flat bullet list. Keep important terms and steps. Use only the information below; do not add facts:\n",
       "simplify":"Rewrite in very simple English, short sentences:\n","translate_sw":"Translate into Kiswahili:\n","translate_en":"Translate into English:\n","explain":"Explain with one everyday example for a beginner:\n"}
    if act not in P or not txt: return jsonify(error="Choose an action and provide text"),400
    if over_quota(g.user): return jsonify(error="You have reached your daily AI limit"),429
    a=llm(P[act]+txt,SYS)
    if a is None:
        db.session.add(Interaction(user_id=g.user.id,intent="assist",used_llm=False)); db.session.commit(); return jsonify(error="INUA AI is temporarily unavailable. You can still use read-aloud and the Simplify setting in Profile."),503
    db.session.add(Interaction(user_id=g.user.id,intent="assist",used_llm=True)); db.session.commit(); return jsonify(text=a)

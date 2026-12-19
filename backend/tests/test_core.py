import unittest, sys, os; sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from unittest import mock
from app import create_app
from app.extensions import db
from app.models import Interaction, User, Job
def png():
    import io
    from PIL import Image
    b = io.BytesIO(); Image.new("RGB", (4, 4)).save(b, "PNG"); b.seek(0); return b

class T(unittest.TestCase):
    def setUp(s): s.app=create_app({"SQLALCHEMY_DATABASE_URI":"sqlite://","TESTING":True}); s.c=s.app.test_client()
    def reg(s,em="a@x.org",role="individual"):
        r=s.c.post("/api/auth/register",json={"email":em,"password":"password123","role":role}); return {"Authorization":"Bearer "+r.json["token"]}
    def test_auth_required(s): s.assertEqual(s.c.get("/api/jobs").status_code,401)
    def test_bad_register(s): s.assertEqual(s.c.post("/api/auth/register",json={"email":"x","password":"1"}).status_code,400); s.assertEqual(s.c.post("/api/auth/register",json={"email":"a@x.org","password":"password123","role":"admin"}).status_code,400)
    def test_login(s): s.reg(); s.assertEqual(s.c.post("/api/auth/login",json={"email":"a@x.org","password":"bad"}).status_code,401); s.assertEqual(s.c.post("/api/auth/login",json={"email":"a@x.org","password":"password123"}).status_code,200)
    def test_admin_forbidden(s): h=s.reg(); s.assertEqual(s.c.get("/api/admin/users",headers=h).status_code,403)
    def test_match_gap_to_lesson_to_skill(s):
        from app.models import Lesson
        h=s.reg(); s.c.put("/api/profile",json={"skills":["Communication","Customer service","Computer basics"]},headers=h)
        pick=lambda: [x for x in s.c.get("/api/jobs",headers=h).json["jobs"] if x["title"].startswith("Remote Customer")][0]
        j=pick(); s.assertEqual(j["match"]["gap"],["CRM tools"]); s.assertEqual(j["next_step"]["type"],"learn")
        course=[c for c in s.c.get("/api/learning/courses",headers=h).json["courses"] if c["id"]==j["next_step"]["course_id"]][0]
        with s.app.app_context(): answers={l["id"]:db.session.get(Lesson,l["id"]).answer for l in course["lessons"]}
        wrong=s.c.post(f"/api/learning/lessons/{course['lessons'][0]['id']}/answer",json={"answer":(answers[course['lessons'][0]['id']]+1)%2},headers=h).json; s.assertFalse(wrong["correct"])
        for l in course["lessons"]: r=s.c.post(f"/api/learning/lessons/{l['id']}/answer",json={"answer":answers[l["id"]]},headers=h).json; s.assertTrue(r["correct"])
        s.assertTrue(r["course_complete"]); s.assertIn("CRM tools",r["skills_added"]); s.assertEqual(pick()["match"]["score"],4)
    def test_cv_never_invents(s):
        h=s.reg(); r=s.c.get("/api/career/cv",headers=h).json; s.assertIn("experience",r["missing"]); s.assertIsNone(r["sections"]["experience"])
    def test_cv_uses_profile_name(s):
        h=s.reg(); s.c.put("/api/profile",json={"name":"Amina"},headers=h)
        s.c.put("/api/career/cv",json={"name":"Different name"},headers=h)
        r=s.c.get("/api/career/cv",headers=h).json
        s.assertEqual(r["sections"]["name"],"Amina"); s.assertNotIn("name",r["missing"])
    def test_chat_work_and_unavailable(s):
        h=s.reg(); r=s.c.post("/api/ai/chat",json={"message":"I need a remote job"},headers=h).json; s.assertEqual(r["intent"],"work"); s.assertEqual(r["next"]["type"],"add_skills")
        s.assertEqual(s.c.post("/api/ai/chat",json={"message":"Translate this into Kiswahili"},headers=h).status_code,503)
    def test_business_plan(s):
        h=s.reg(); r=s.c.put("/api/business/plan",json={"what":"bags"},headers=h).json; s.assertFalse(r["complete"])
        r=s.c.put("/api/business/plan",json={"who":"students","where":"market","cost":"300","price":"500","marketing":"WhatsApp"},headers=h).json; s.assertEqual(r["pricing"]["profit_per_item"],200)
    def test_employer_flow(s):
        e=s.reg("e@x.org","employer"); s.assertEqual(s.c.post("/api/employer/jobs",json={"title":"Test job","skills":["Data entry"]},headers=e).status_code,201)
        i=s.reg("i@x.org"); s.assertEqual(s.c.post("/api/employer/jobs",json={"title":"Test job","skills":[]},headers=i).status_code,403)
        s.assertEqual(len([j for j in s.c.get("/api/jobs",headers=i).json["jobs"] if j["title"]=="Test job"]),0)
    def test_admin_approve(s):
        s.reg("a@x.org"); 
        with s.app.app_context(): u=User.query.first(); u.role="admin"; db.session.commit()
        r=s.c.post("/api/auth/login",json={"email":"a@x.org","password":"password123"}); h={"Authorization":"Bearer "+r.json["token"]}
        s.assertEqual(s.c.get("/api/admin/users",headers=h).status_code,200)
    def real(s,jid):
        from app.models import Job
        with s.app.app_context(): db.session.get(Job,jid).sample=False; db.session.commit()
    def test_apply_needs_confirm(s):
        h=s.reg(); s.real(1); s.assertEqual(s.c.post("/api/jobs/1/apply",json={},headers=h).status_code,400); s.assertEqual(s.c.post("/api/jobs/1/apply",json={"confirm":True},headers=h).status_code,201); s.assertEqual(s.c.post("/api/jobs/1/apply",json={"confirm":True},headers=h).status_code,409)
    def test_image_validation(s):
        import io; h=s.reg(); s.assertEqual(s.c.post("/api/ai/image",headers=h).status_code,400)
        s.assertEqual(s.c.post("/api/ai/image",data={"image":(io.BytesIO(b"not an image"),"a.png")},headers=h).status_code,400)
        s.assertEqual(s.c.post("/api/ai/image",data={"image":(png(),"a.png")},headers=h).status_code,503)
    def test_profile_images_persist_after_login_for_users_and_admins(s):
        import io
        accounts = []
        for email in ("learner@x.org", "admin@x.org"):
            headers = s.reg(email)
            if email.startswith("admin"):
                with s.app.app_context():
                    user = User.query.filter_by(email=email).first()
                    user.role = "admin"
                    db.session.commit()
            accounts.append((email, headers))

        for email, headers in accounts:
            uploaded = s.c.post("/api/profile/image", data={"image": (png(), "profile.png")}, headers=headers)
            s.assertEqual(uploaded.status_code, 200)
            s.assertTrue(uploaded.json["profile_image"].startswith("data:image/jpeg;base64,"))

            login = s.c.post("/api/auth/login", json={"email": email, "password": "password123"})
            signed_in = {"Authorization": "Bearer " + login.json["token"]}
            profile = s.c.get("/api/profile", headers=signed_in).json
            s.assertEqual(profile["profile_image"], uploaded.json["profile_image"])

        invalid = s.c.post(
            "/api/profile/image",
            data={"image": (io.BytesIO(b"invalid image"), "profile.png")},
            headers=accounts[0][1],
        )
        s.assertEqual(invalid.status_code, 400)
    def test_employer_sees_no_prefs(s):
        e=s.reg("e@x.org","employer"); i=s.reg("i@x.org"); r=s.c.post("/api/employer/jobs",json={"title":"Test job","skills":["Data entry"]},headers=e).json
        with s.app.app_context():
            Job.query.get(r["id"]).approved=True; db.session.commit()
        s.c.put("/api/profile",json={"prefs":{"sign_language":True}},headers=i); s.c.post(f"/api/jobs/{r['id']}/apply",json={"confirm":True},headers=i)
        a=s.c.get("/api/employer/applications",headers=e).json["applications"]; s.assertEqual(len(a),1); s.assertNotIn("prefs",a[0]); s.assertNotIn("sign_language",str(a[0]))
    def test_ai_assist_honest_failure(s):
        h=s.reg(); s.assertEqual(s.c.post("/api/ai/assist",json={"action":"simplify","text":"hello world"},headers=h).status_code,503); s.assertEqual(s.c.post("/api/ai/assist",json={"action":"x","text":"a"},headers=h).status_code,400)
    def test_ai_assist_and_image_respect_daily_limit(s):
        h=s.reg()
        with s.app.app_context():
            user=User.query.filter_by(email="a@x.org").first()
            db.session.add(Interaction(user_id=user.id,intent="chat",used_llm=True))
            db.session.commit()
        with mock.patch.dict(os.environ,{"AI_DAILY_LIMIT":"1"}):
            assist=s.c.post("/api/ai/assist",json={"action":"simplify","text":"hello world"},headers=h)
            image=s.c.post("/api/ai/image",data={"image":(png(),"image.png")},headers=h)
        s.assertEqual(assist.status_code,429)
        s.assertEqual(image.status_code,429)
    def test_explain_rules_fallback(s):
        h=s.reg(); r=s.c.get("/api/jobs/1/explain",headers=h).json; s.assertEqual(r["source"],"rules"); s.assertIn("Next step",r["text"])
    def test_cv_summary_needs_facts(s):
        h=s.reg(); s.assertEqual(s.c.post("/api/career/cv/summary",headers=h).status_code,400); s.c.put("/api/career/cv",json={"role":"Support","experience":"Helped customers"},headers=h); s.assertEqual(s.c.post("/api/career/cv/summary",headers=h).status_code,503)
if __name__=="__main__": unittest.main()

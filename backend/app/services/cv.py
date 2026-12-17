CORE = ["role", "experience", "education"]
OPTIONAL = ["projects", "certifications"]


def build_cv(user):
    """The CV is assembled only from what the user typed. Anything missing is reported, never invented."""
    data = user.cv or {}
    missing = [f for f in CORE if not data.get(f)]
    if not user.skills:
        missing.append("skills")
    sections = {k: data.get(k) for k in CORE + OPTIONAL}
    sections["name"] = user.name
    sections["skills"] = user.skills or []
    return {"sections": sections, "missing": missing, "note": "Only information you provided is used."}

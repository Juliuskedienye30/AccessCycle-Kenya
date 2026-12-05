"""Learning plans built from the user's goal and their saved progress."""
from ..models import Course, ExamAttempt
from .matching import done_ids

GOAL_WORDS = {
    "Digital Marketing": ["marketing", "social media", "advertis", "promot", "followers"],
    "Computer Basics": ["computer", "excel", "spreadsheet", "typing", "office", "email"],
    "Graphic Design": ["design", "canva", "poster", "logo"],
    "Digital Freelancing": ["freelanc", "gig", "client"],
    "Online Business": ["online business", "sell", "shop", "e-commerce", "ecommerce"],
    "Data Structures and Algorithms with C++": ["data structures", "algorithm", "c++", "cpp", "program design", "programming methodology"],
}


def plan_for_goal(user, goal):
    text = (goal or "").lower()
    courses = Course.query.all()
    course = next((c for c in courses if any(w in text for w in GOAL_WORDS.get(c.title, []))), None)
    if not course:
        return {"matched": False, "message": "I could not match that to a course yet. Choose one below.", "courses": [{"id": c.id, "title": c.title} for c in courses]}
    if not course.lessons and course.modules:
        passed_modules = {
            attempt.module_id
            for attempt in ExamAttempt.query.filter_by(user_id=user.id, passed=True).all()
        }
        steps = [{"module_id": m.id, "title": m.title, "done": m.id in passed_modules} for m in course.modules]
        finished = sum(s["done"] for s in steps)
        beginner_words = any(w in text for w in ("know nothing", "beginner", "never", "from scratch"))
        level = "completed" if finished == len(steps) else "beginner" if (finished == 0 or beginner_words) else "continuing"
        nxt = next((s["module_id"] for s in steps if not s["done"]), None)
        return {"matched": True, "curriculum": True, "course": {"id": course.id, "title": course.title}, "level": level,
                "level_source": "your saved progress", "steps": steps, "next_module_id": nxt, "grants": course.grants}
    done = done_ids(user)
    steps = [{"lesson_id": l.id, "title": l.title, "done": l.id in done} for l in course.lessons]
    finished = sum(s["done"] for s in steps)
    beginner_words = any(w in text for w in ("know nothing", "beginner", "never", "from scratch"))
    level = "completed" if finished == len(steps) else "beginner" if (finished == 0 or beginner_words) else "continuing"
    nxt = next((s["lesson_id"] for s in steps if not s["done"]), None)
    return {"matched": True, "course": {"id": course.id, "title": course.title}, "level": level, "level_source": "your saved progress",
            "steps": steps, "next_lesson_id": nxt, "grants": course.grants}

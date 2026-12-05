import re

BANK = {
    "Customer service": "Tell me about a time you helped an unhappy customer.",
    "Communication": "How do you make sure someone understood your message?",
    "Data entry": "How do you check your work for mistakes?",
    "Social media": "How would you grow followers for a small business?",
    "Graphic design": "Walk me through how you would design a poster.",
    "Content writing": "How do you decide what to write about for a new audience?",
    "Freelancing": "How do you handle a client who changes the brief?",
    "Computer basics": "Which computer programs are you comfortable with?",
    "CRM tools": "How would you keep track of customer conversations?",
    "Online selling": "How would you handle a buyer who says an item never arrived?",
}


def questions_for(job=None):
    """Two general questions, then one for each skill the job asks for (maximum five)."""
    qs = ["Tell me about yourself.", "Why do you want this job?" if job else "Describe a time you helped someone."]
    if job:
        qs += [BANK[s] for s in job.skills if s in BANK]
    return qs[:5]


def eval_answer(text):
    """Simple, transparent rule-based scoring. Labelled as such in the response."""
    words = len(text.split())
    example = bool(re.search(r"for example|when i|once|\d", text, re.I))
    relevant = bool(re.search(r"customer|team|help|learn|skill|work|experience", text, re.I))
    scores = {"clarity": min(10, round(words / 6)), "relevance": 8 if relevant else 5, "specificity": 9 if example else 4}
    return {"scores": scores, "method": "rule-based", "improve": "Add one specific example of what you did." if not example else "Good. Try the next question."}

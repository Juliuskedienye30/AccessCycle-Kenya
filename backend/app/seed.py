"""Seed data. Courses are real content and always seeded. Sample jobs are placeholders for staging and training only: they are flagged
sample=True, shown with a "Sample listing" label, cannot be applied to, and are OFF by default in production (SEED_SAMPLE_JOBS=1 to enable)."""
import os
from datetime import date, timedelta

from .extensions import db
from .models import Course, Job, Lesson

# title, employer, location, mode, skills, level, category, requirements
JOBS = [
    ("Remote Customer Support Agent", "Savannah Support Co", "Remote (Kenya)", "remote", ["Communication", "Customer service", "Computer basics", "CRM tools"], "entry", "Customer support", "Clear written English or Kiswahili. Comfortable with email and chat. You will learn the CRM tool on the job."),
    ("Social Media Assistant", "Lake Crafts Kisumu", "Kisumu", "hybrid", ["Social media", "Content writing", "Graphic design"], "entry", "Marketing", "Post daily for a craft business, reply to buyers, make simple images in Canva."),
    ("Data Entry Clerk", "Mwangaza Records", "Remote (Kenya)", "remote", ["Data entry", "Computer basics"], "entry", "Administration", "Accurate typing into spreadsheets. Attention to detail."),
    ("Freelance Graphic Designer", "Pwani Events", "Remote (Kenya)", "gig", ["Graphic design", "Freelancing", "Communication"], "intermediate", "Design", "Posters and flyers for events. Portfolio of 3 samples. Meets deadlines."),
    ("Online Shop Assistant", "Mombasa Fashion Hub", "Mombasa", "on-site", ["Customer service", "Online selling", "Computer basics"], "entry", "Retail", "Help shoppers, update the online shop, pack orders."),
    ("Freelance Content Writer", "Nairobi Digital Media", "Remote (Kenya)", "gig", ["Content writing", "Freelancing", "Communication"], "entry", "Writing", "Short articles for small businesses. Good English. Reliable delivery."),
    ("Virtual Assistant", "Kilimani Consulting", "Remote (Kenya)", "remote", ["Communication", "Computer basics", "Data entry"], "entry", "Administration", "Manage email, calendars and simple spreadsheets for a small team."),
    ("Digital Marketing Intern", "Rift Valley Agro", "Nakuru", "internship", ["Social media", "Content writing"], "entry", "Marketing", "3-month internship. Help promote farm products online."),
    ("Customer Care Representative", "Safari Telecom Partners", "Nairobi", "hybrid", ["Customer service", "Communication", "CRM tools"], "entry", "Customer support", "Answer customer queries by phone and chat. Training provided."),
    ("Poster and Flyer Designer", "Coastal Print House", "Remote (Kenya)", "gig", ["Graphic design", "Communication"], "entry", "Design", "Design print-ready posters from a short brief."),
    ("E-commerce Assistant", "Kisumu Home Goods", "Remote (Kenya)", "remote", ["Online selling", "Social media", "Data entry"], "entry", "Retail", "List products, update prices and stock, answer buyer messages."),
    ("Transcription Typist", "Clear Notes Kenya", "Remote (Kenya)", "gig", ["Data entry", "Computer basics", "Communication"], "entry", "Administration", "Type audio recordings into clean text. Headphones and a quiet space."),
    ("Community Manager Intern", "Youth Hub Nairobi", "Nairobi", "internship", ["Social media", "Communication", "Content writing"], "entry", "Marketing", "Run a youth community group online and share weekly updates."),
    ("Freelance Social Media Manager", "Craft Collective", "Remote (Kenya)", "gig", ["Social media", "Content writing", "Freelancing"], "intermediate", "Marketing", "Plan and post content for 2-3 small brands. Monthly report."),
]

# course, skills granted, lessons: (title, body, simple text, question, options, correct index, explanation)
COURSES = [
    ("Computer Basics", ["Computer basics", "Data entry", "CRM tools"], [
        ("Files and folders", "A file holds your work, such as a CV. A folder groups files. Give files clear names and keep one folder for each purpose.", "Keep files in folders with clear names.", "Which file name is easiest to find later?", ["final", "CV-Amina-2026", "new new 2"], 1, "A name with your name and the year tells you what the file is."),
        ("Email and safe passwords", "Use a long password you can remember, like three words together. Never share it. Check who sent an email before you open a link.", "Use a long password. Never share it.", "Which password is safest?", ["12345678", "my-red-goat-drinks-tea", "password"], 1, "Long passwords made of words are hard to guess and easy to remember."),
        ("Spreadsheets and customer records", "A spreadsheet stores lists in rows and columns. A CRM tool is a customer list that also remembers each chat or order.", "A spreadsheet keeps lists. A CRM remembers customers.", "What does a CRM tool store?", ["Customer details and past contact", "Only photos", "Passwords"], 0, "A CRM keeps who the customer is and what you said to them."),
    ]),
    ("Digital Marketing", ["Social media", "Content writing"], [
        ("Digital marketing basics", "Digital marketing means showing your product or skill online so the right people find you. Start with one channel, such as WhatsApp Business or Facebook.", "Show your work online. Start with one channel.", "Where should a beginner start?", ["Every platform at once", "One channel done well", "Nowhere"], 1, "One channel done well beats five left empty."),
        ("Social media for a small business", "Pick the place where your customers already spend time. In Kenya, WhatsApp Business and Facebook are very common. Post on a regular schedule.", "Go where your customers are. Post regularly.", "How do you choose a platform?", ["Where my customers already are", "The newest one", "All of them"], 0, "You reach buyers fastest where they already are."),
        ("Content creation", "Good posts have a clear photo, one short message, and a way to contact you. Post at the same times each week.", "Photo, short message, contact details.", "What should every post include?", ["A way to contact you", "Long stories", "No photo"], 0, "Without contact details, interested people cannot buy."),
    ]),
    ("Graphic Design", ["Graphic design"], [
        ("Design basics", "Use two or three colours, one clear font, and plenty of space. Make the most important words the biggest.", "Few colours. Big clear words.", "How many colours should a simple poster use?", ["Two or three", "Ten", "As many as possible"], 0, "Few colours keep the message easy to read."),
        ("Using Canva", "Canva has free templates. Pick a template, change the words and colours, and download it as a PNG to share on social media.", "Pick a template. Change it. Download as PNG.", "Which file type suits social media?", ["PNG", "DOCX", "ZIP"], 0, "PNG images open everywhere and keep text sharp."),
        ("Posters that work", "A poster needs one headline, one picture, and one action, such as a phone number to call.", "One headline, one picture, one action.", "What should a poster ask people to do?", ["One clear action", "Everything", "Nothing"], 0, "One clear action is easier to follow."),
    ]),
    ("Digital Freelancing", ["Freelancing", "Communication", "Customer service"], [
        ("Winning your first gig", "Read the job twice. Reply with who you are, what you will deliver, when, and the price. Be polite and answer quickly.", "Say what you deliver, when, and the price.", "What should your first message include?", ["What you will deliver and when", "Only hello", "A long life story"], 0, "Clients want to know what they get and when."),
        ("Pricing your work", "Estimate your hours, multiply by your hourly rate, and add a small buffer. Agree the price in writing before you start.", "Agree the price in writing first.", "Before you start work you should:", ["Agree the price in writing", "Start and discuss later", "Work for free"], 0, "A written price protects you and the client."),
        ("Working with clients online", "Reply within a day, confirm the plan, send short updates, and ask for feedback when you finish.", "Reply fast. Send short updates.", "Which is a good habit?", ["Send short updates", "Disappear until done", "Reply after a week"], 0, "Updates build trust and avoid surprises."),
    ]),
    ("Online Business", ["Online selling"], [
        ("Selling safely", "Show clear photos and prices. Confirm delivery and payment before sending goods. Keep chat records.", "Agree price and delivery before you ship.", "When do you confirm payment?", ["Before sending goods", "Never", "After a year"], 0, "Confirming first protects you and the buyer."),
        ("Photos and prices", "Take photos in daylight, show the whole item, and write the price and size in the post.", "Daylight photos. Price and size in the post.", "What is the best light for photos?", ["Daylight", "A dark room", "Flash only"], 0, "Daylight shows true colours."),
        ("Customer service online", "Greet customers, answer quickly, be honest about delivery times, and say sorry if something goes wrong.", "Be quick and honest. Say sorry if needed.", "If delivery is late you should:", ["Tell the customer honestly and apologise", "Ignore the message", "Block the customer"], 0, "Honesty keeps customers."),
    ]),
]


def seed(sample_jobs=None):
    """Insert the courses if there are none, and the sample jobs if enabled and not already present."""
    if sample_jobs is None:
        production = os.getenv("APP_ENV") == "production"
        sample_jobs = os.getenv("SEED_SAMPLE_JOBS", "0" if production else "1") == "1"
    if sample_jobs and not Job.query.filter_by(sample=True).first():
        deadline = (date.today() + timedelta(days=60)).isoformat()
        for title, employer, location, mode, skills, level, category, requirements in JOBS:
            db.session.add(Job(title=title, employer=employer, location=location, mode=mode, skills=skills, experience_level=level, category=category,
                               requirements=requirements, description=f"{title} at {employer}. {requirements}", deadline=deadline, approved=True, sample=True))
    if not Course.query.first():
        for title, grants, lessons in COURSES:
            course = Course(title=title, grants=grants)
            db.session.add(course)
            for position, (lt, body, simple, question, options, answer, explain) in enumerate(lessons):
                course.lessons.append(Lesson(position=position, title=lt, body=body, simple=simple, question=question, options=options, answer=answer, explain=explain))
    db.session.commit()

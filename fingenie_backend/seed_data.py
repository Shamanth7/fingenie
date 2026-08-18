"""
Run once to populate the database with starter data:
    python seed_data.py
"""
from db import SessionLocal, Base, engine
from models import Lesson, Quiz, Tip, Media, AgeBand, Quest, WalletKind
from datetime import datetime

Base.metadata.create_all(bind=engine)
db = SessionLocal()

# This file seeds starter course content for the app.
# To add a new course or topic, update these sections:
#   1) lessons_data: add lesson entries for the course
#   2) quizzes_data: add quiz questions linked by lesson index
#   3) tips_data: add age-band tips for the course
#   4) media_data: add supplemental media for the course
#
# Lesson tuple format:
#   (title, content, age_band, topic, video_url, order)
# Quiz tuple format:
#   (lesson index, question, options, answer_index, explanation)
# Tip tuple format:
#   (category, age_band, text)
# Media tuple format:
#   (title, url, age_band, category)

# ── Lessons ───────────────────────────────────────────────────────────────────
lessons_data = [
    # KIDS 8-10
    ("What is Money?",
     "Money is used to buy things we need and want. Coins and notes are both money!",
     AgeBand.KIDS, "savings", "https://www.youtube.com/watch?v=rYZ8YFjpBo0", 1),

    ("Piggy Bank Power",
     "Saving even small amounts adds up over time. Every coin counts!",
     AgeBand.KIDS, "savings", "https://www.youtube.com/watch?v=HkdgAFer7o8", 2),

    ("Pocket Money Basics",
     "Use three jars: **Save**, **Spend**, and **Share**. Split your pocket money each week.",
     AgeBand.KIDS, "budgeting", "https://www.youtube.com/watch?v=MCbAQM1gKBs", 3),

    # TWEENS 11-14
    ("Bank Accounts 101",
     "A savings account keeps your money safe and earns interest.",
     AgeBand.TWEENS, "banking", "https://www.youtube.com/watch?v=9lFhToMQzaY", 1),

    ("Debit & Prepaid Cards",
     "A debit card lets you spend money you already have. Keep your PIN secret!",
     AgeBand.TWEENS, "debit_card", "https://www.youtube.com/watch?v=dvSBDDhs8eQ", 2),

    ("Smart Budgeting",
     "Try the **50/30/20 rule**: 50% needs, 30% wants, 20% savings.",
     AgeBand.TWEENS, "budgeting", "https://www.youtube.com/watch?v=sVKQn2I4HDM", 3),

    # TEENS 14-18
    ("Credit Cards & Scores",
     "A credit card lets you borrow money. Always pay the full balance.",
     AgeBand.TEENS, "credit_card", "https://www.youtube.com/watch?v=CqQEBMdHgvI", 1),

    ("Investing Basics",
     "Stocks represent ownership in a company. Index funds spread risk.",
     AgeBand.TEENS, "investment", "https://www.youtube.com/watch?v=gFQNPmLKj1k", 2),

    ("Advanced Budgeting",
     "Zero-based budgeting assigns every rupee a job.",
     AgeBand.TEENS, "budgeting", "https://www.youtube.com/watch?v=sVKQn2I4HDM", 3),
]

lesson_objects = []
for title, content, band, topic, vid, order in lessons_data:
    lesson = Lesson(title=title, content=content, age_band=band, topic=topic, video_url=vid, order=order)
    db.add(lesson)
    lesson_objects.append(lesson)

db.commit()

# ── Quizzes ───────────────────────────────────────────────────────────────────
# Add quiz questions for lessons above. Use the lesson index from lessons_data.
quizzes_data = [
    # lesson index (0-based), question, options, answer_index, explanation
    (0, "What do we use money for?",
     ["Buying things we need", "Throwing away", "Decorating walls", "Nothing"],
     0, "Money lets us buy things we need and want!"),

    (1, "What happens when you save small amounts regularly?",
     ["Nothing changes", "They add up over time", "You lose money", "Banks take it"],
     1, "Even small savings compound into bigger amounts over time."),

    (2, "In the 3-jar method, what are the jars?",
     ["Save, Spend, Share", "Buy, Sell, Trade", "Earn, Lose, Borrow", "None of these"],
     0, "The three jars help you plan: Save for future, Spend for now, Share for others."),

    (3, "Which account earns interest?",
     ["Current account", "Savings account", "Debit card", "Wallet"],
     1, "Savings accounts earn interest — your bank pays you to keep money there."),

    (3, "Who can open a bank account?",
     ["Only businessmen", "Only students", "Any eligible individual", "Only government employees"],
     3
     , "Savings accounts earn interest — your bank pays you to keep money there."),

    (4, "Who should know your debit card PIN?",
     ["Only you", "Your friends", "Shop owners", "Everyone"],
     0, "Your PIN is private. Never share it with anyone."),

    (5, "In the 50/30/20 rule, what does 20% go to?",
     ["Needs", "Wants", "Savings", "Taxes"],
     2, "20% of income goes to savings and financial goals."),

    (6, "What happens if you only pay the minimum on a credit card?",
     ["Nothing", "You earn rewards", "Interest charges build up", "Balance disappears"],
     2, "Paying only the minimum means interest accumulates, costing you more."),

    (7, "What is an index fund?",
     ["A single stock", "A fund tracking many stocks", "A savings account", "A loan"],
     1, "Index funds spread risk by tracking a basket of stocks like Nifty 50."),

    (8, "What is a zero-based budget?",
     ["Spending nothing", "Assigning every rupee a purpose", "Random spending", "Saving 100%"],
     1, "Every rupee is allocated — income minus all budget items equals zero."),
]

for i, (lesson_idx, question, options, answer_index, explanation) in enumerate(quizzes_data):
    db.add(Quiz(
        lesson_id    = lesson_objects[lesson_idx].id,
        question     = question,
        options      = options,
        answer_index = answer_index,
        explanation  = explanation,
        points       = 50,
    ))

db.commit()

# ── Tips ──────────────────────────────────────────────────────────────────────
# Add tip entries for each age band/course topic.
tips_data = [
    ("pocket", AgeBand.KIDS,   "Split your pocket money into Save/Spend/Share jars every week."),
    ("family", AgeBand.KIDS,   "Ask your parents to show you the grocery receipt and add it up!"),
    ("chores", AgeBand.KIDS,   "Do extra chores to earn more coins and practise saving."),

    ("pocket", AgeBand.TWEENS, "Set a savings goal — label your jar with what you're saving for."),
    ("family", AgeBand.TWEENS, "Help plan a simple grocery budget with your family this week."),
    ("chores", AgeBand.TWEENS, "Track paid chores as income in your wallet app."),

    ("pocket", AgeBand.TEENS,  "Automate savings: transfer 20% on the same day you receive money."),
    ("family", AgeBand.TEENS,  "Offer to manage a small household budget to practise real skills."),
    ("chores", AgeBand.TEENS,  "Turn skills (design, tutoring, coding) into a paid side hustle."),
]

for cat, band, text in tips_data:
    db.add(Tip(category=cat, age_band=band, text=text))

db.commit()

# ── Media ─────────────────────────────────────────────────────────────────────
# Add media resources that support course lessons and topics.
media_data = [
    ("What is Money?",          "https://www.youtube.com/watch?v=rYZ8YFjpBo0", AgeBand.KIDS,   "animation"),
    ("Piggy Bank Savings",      "https://www.youtube.com/watch?v=HkdgAFer7o8", AgeBand.KIDS,   "video"),
    ("How Bank Accounts Work",  "https://www.youtube.com/watch?v=9lFhToMQzaY", AgeBand.TWEENS, "video"),
    ("Debit Card Explained",    "https://www.youtube.com/watch?v=dvSBDDhs8eQ", AgeBand.TWEENS, "animation"),
    ("Intro to Investing",      "https://www.youtube.com/watch?v=gFQNPmLKj1k", AgeBand.TEENS,  "video"),
    ("Credit Score Explained",  "https://www.youtube.com/watch?v=CqQEBMdHgvI", AgeBand.TEENS,  "video"),
]

for title, url, band, cat in media_data:
    db.add(Media(title=title, url=url, age_band=band, category=cat))

db.commit()

# ── Monthly Quest ─────────────────────────────────────────────────────────────
month = datetime.utcnow().strftime("%Y-%m")
db.add(Quest(
    name         = "Super Saver",
    description  = "Who saves the most this month? Track your income in the wallet to compete!",
    metric       = "savings",
    month        = month,
    reward_coins = 300,
    reward_badge = "Saver Star",
))
db.commit()
db.close()

print("✅  Database seeded successfully!")

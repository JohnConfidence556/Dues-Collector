from app.services.ai import draft_from_announcement, ExtractionError

samples = [
    "300L dues is 5,000 naira and handout is 1,500. Pay before Friday 8th January. Don't forget!",
    "Excursion fee na 12k, pay before 15th Jan",
    "Class, pls remember to come for the meeting tomorrow",
]

for text in samples:
    print("MESSAGE:", text)
    try:
        for draft in draft_from_announcement(text):
            print(draft.model_dump())
    except ExtractionError as error:
        print("FAILED:", error)
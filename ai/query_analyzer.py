
from ai.date_parser import extract_event_date


def analyze_query(query):
    query_lower = query.lower()

    event_date = extract_event_date(query)

    date_questions = [
        "что я делала",
        "что я делал",
        "что произошло",
        "где я была",
        "где я был",
        "что случилось",
        "что происходило"
    ]

    asks_about_events = any(
        phrase in query_lower
        for phrase in date_questions
    )

    return {
        "event_date": event_date,
        "asks_about_events": asks_about_events
    }

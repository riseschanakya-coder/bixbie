import datetime


def handle_command(message):
    text = message.strip().lower()

    if text in {"time", "what time is it", "tell me the time"}:
        now = datetime.datetime.now().strftime("%I:%M %p")
        return f"The time is {now}."

    if text in {"date", "what date is it", "tell me the date"}:
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        return f"Today is {today}."

    if text in {"open google", "google"}:
        return "Google is available at https://www.google.com."

    if text in {"open youtube", "youtube"}:
        return "YouTube is available at https://www.youtube.com."

    if text in {"who are you", "introduce yourself"}:
        return "I am JARVIS, your personal AI assistant."

    if text in {"help", "commands"}:
        return (
            "I can tell you the time or date, share demo responses, and provide "
            "links to Google or YouTube. Add an OpenAI API key for AI conversations."
        )

    return None

"""
Conversational Wellness Companion (Chatbot Engine)
---------------------------------------------------
A hybrid rule-based + sentiment-aware chatbot. It matches student messages
against a set of intents (greeting, stress, anxiety, sleep, motivation,
loneliness, gratitude, crisis, goodbye, fallback) using keyword matching,
and tailors its reply using the sentiment score of the message.

This is intentionally lightweight (no external API calls / no large
language model dependency) so the project runs fully offline, which keeps
it simple to demo and evaluate for an academic setting. The architecture
is modular, so `match_intent()` could later be swapped for an ML text
classifier (see notebooks/sentiment_model_training.ipynb) or an LLM API
without changing the rest of the app.
"""
import random
from app.sentiment import analyze_sentiment

INTENTS = {
    "crisis": {
        "keywords": ["suicide", "kill myself", "want to die", "end it all",
                     "self harm", "hurting myself", "no reason to live"],
        "responses": [
            "I'm really concerned about what you just shared, and I'm glad you told me. "
            "You deserve immediate support from a real person who can help right now. "
            "Please reach out to a campus counselor, a trusted adult, or a crisis helpline "
            "in your country. You are not alone in this."
        ],
    },
    "greeting": {
        "keywords": ["hi", "hello", "hey", "good morning", "good evening"],
        "responses": [
            "Hi there! I'm your Wellness Companion. How are you feeling today?",
            "Hello! It's good to see you. What's on your mind right now?",
        ],
    },
    "stress": {
        "keywords": ["stress", "stressed", "overwhelmed", "pressure", "deadline", "exam", "exams"],
        "responses": [
            "It sounds like you're carrying a lot right now. Try breaking your work into "
            "smaller tasks, and remember to take short breaks — even 5 minutes helps.",
            "Exam and deadline pressure is really common among students. Would you like a "
            "quick breathing exercise, or tips on prioritizing your tasks?",
        ],
    },
    "anxiety": {
        "keywords": ["anxious", "anxiety", "nervous", "panic", "worried", "worry"],
        "responses": [
            "Anxiety can feel overwhelming. Try the 4-7-8 breathing technique: inhale for 4 "
            "seconds, hold for 7, exhale for 8. Would you like to log this feeling in your mood tracker?",
            "It's okay to feel anxious sometimes. Grounding yourself with 5 things you can see, "
            "4 you can touch, 3 you can hear, 2 you can smell, and 1 you can taste can help.",
        ],
    },
    "sleep": {
        "keywords": ["can't sleep", "insomnia", "tired", "sleep", "exhausted"],
        "responses": [
            "Sleep struggles are tough, especially during busy academic periods. Try keeping a "
            "consistent sleep schedule and limiting screens 30 minutes before bed.",
        ],
    },
    "loneliness": {
        "keywords": ["lonely", "alone", "no friends", "isolated"],
        "responses": [
            "Feeling lonely is hard, and I'm glad you're talking about it. Consider joining a "
            "campus club or study group — even one small connection can help.",
        ],
    },
    "motivation": {
        "keywords": ["unmotivated", "lazy", "can't focus", "procrastinate", "procrastinating"],
        "responses": [
            "Low motivation happens to everyone. Try the 'two-minute rule': commit to just two "
            "minutes of a task — often that's enough to build momentum.",
        ],
    },
    "gratitude": {
        "keywords": ["thank you", "thanks", "appreciate"],
        "responses": ["You're very welcome! I'm always here whenever you need to talk."],
    },
    "goodbye": {
        "keywords": ["bye", "goodbye", "see you", "talk later"],
        "responses": ["Take care of yourself! Remember to check in with your mood tracker later."],
    },
}

FALLBACK_RESPONSES = [
    "Thanks for sharing that with me. Can you tell me a bit more about how you're feeling?",
    "I'm here to listen. Would you like to log this in your mood tracker or journal?",
]


def match_intent(message: str) -> str:
    lowered = message.lower()
    for intent, data in INTENTS.items():
        for keyword in data["keywords"]:
            if keyword in lowered:
                return intent
    return "fallback"


def generate_reply(message: str) -> dict:
    """
    Returns dict with: reply text, matched intent, and sentiment analysis
    of the user's message (used by the UI to color-code chat bubbles and
    to decide whether to show a crisis-resources banner).
    """
    sentiment = analyze_sentiment(message)
    intent = match_intent(message)

    if intent == "crisis" or sentiment["risk_flag"]:
        reply = INTENTS["crisis"]["responses"][0]
        intent = "crisis"
    elif intent in INTENTS:
        reply = random.choice(INTENTS[intent]["responses"])
    else:
        reply = random.choice(FALLBACK_RESPONSES)
        if sentiment["label"] == "Negative":
            reply += " It sounds like today has been difficult."
        elif sentiment["label"] == "Positive":
            reply += " I'm glad to hear some positivity in that!"

    return {
        "reply": reply,
        "intent": intent,
        "sentiment": sentiment,
    }

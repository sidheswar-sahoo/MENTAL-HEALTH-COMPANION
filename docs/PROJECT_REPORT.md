# Project Report: AI-Based Mental Health & Wellness Companion for Students

## Abstract

Student populations face rising rates of academic stress, anxiety, and burnout,
yet often underuse traditional mental health services due to stigma, cost, or lack
of awareness. This project, **Mitra**, presents an AI-based mental health and
wellness companion web application designed specifically for students. The system
combines a sentiment-aware conversational chatbot, a daily mood-tracking module,
and a sentiment-analyzed digital journal into a single platform, with an integrated
distress-detection heuristic that surfaces crisis-support resources when needed.
The application is built using Flask, SQLAlchemy, and NLTK's VADER sentiment
analysis engine, and is designed to be lightweight, private, and easily deployable
in an academic or campus setting.

## 1. Introduction

### 1.1 Background
Mental health challenges among students — including anxiety, depression, and
chronic stress — have been widely documented in recent years, exacerbated by
academic pressure, social isolation, and financial concerns. Many students never
seek help from campus counseling centers due to long wait times, stigma, or simply
not recognizing the severity of what they're experiencing until it becomes acute.

### 1.2 Motivation
Digital wellness tools can serve as a low-barrier, always-available first point of
contact — not a replacement for professional care, but a bridge to it. By combining
mood tracking, journaling, and conversational support with lightweight AI-driven
sentiment analysis, students can build self-awareness of their emotional patterns
and be proactively guided toward help when warning signs appear.

### 1.3 Objectives
1. Design and implement a secure, student-friendly web application for daily mental
   wellness check-ins.
2. Build a rule-based, sentiment-aware chatbot capable of empathetic, context-relevant
   responses across common student stressors (exams, sleep, loneliness, motivation).
3. Apply NLP sentiment analysis to journal entries and chat messages to detect
   emotional trends over time.
4. Implement a distress/risk-flag heuristic that proactively surfaces crisis-support
   resources.
5. Visualize mood trends to help students and (optionally) counselors identify
   patterns early.

## 2. Literature Review (Summary)

Prior work on AI-driven mental health tools spans two broad categories: (a)
conversational agents such as Woebot and Wysa, which use structured, CBT-informed
dialogue trees to deliver micro-interventions; and (b) sentiment/emotion
classification research applying NLP techniques (lexicon-based methods like VADER,
and supervised ML/deep learning models) to detect depressive or anxious language in
text, notably in social-media mental-health detection studies. This project draws
on both streams: a structured conversational design (category a) combined with a
lightweight, transparent sentiment engine (category b) that is easy to explain,
audit, and extend within an academic project scope.

## 3. System Design

### 3.1 Architecture Overview
The system follows a classic three-tier web architecture:

```
┌─────────────────────┐      ┌───────────────────────┐      ┌────────────────────┐
│   Presentation Tier  │      │     Application Tier    │      │      Data Tier       │
│  (Jinja2 templates,  │◄────►│   (Flask Blueprints:    │◄────►│  (SQLite via         │
│   Chart.js, CSS)     │      │  auth, mood, journal,   │      │   SQLAlchemy ORM)     │
│                       │      │  chatbot, resources)    │      │  Users / MoodEntry /  │
│                       │      │  + NLTK VADER engine    │      │  JournalEntry /       │
│                       │      │  + Chatbot intent engine│      │  ChatLog tables       │
└─────────────────────┘      └───────────────────────┘      └────────────────────┘
```

### 3.2 Modules
- **Authentication Module**: Registration/login with hashed passwords, session
  management via Flask-Login.
- **Chatbot Module**: Intent-matching engine (`app/chatbot.py`) mapping user
  messages to one of ten intents, blended with VADER sentiment to tailor tone.
- **Sentiment Analysis Module**: `app/sentiment.py` wraps NLTK VADER and a
  distress-keyword heuristic, returning a compound score, label, and risk flag.
- **Mood Tracker Module**: A 1–5 mood scale logged per check-in, exposed as JSON
  for the dashboard's Chart.js line graph.
- **Journal Module**: Free-text entries, sentiment-scored on save, flagged for
  review when distress indicators are present.
- **Resources Module**: Static guidance page for campus counseling, helplines,
  grounding exercises, and academic accommodations.

### 3.3 Database Schema (Simplified ER Description)
- **User** (1) — (many) **MoodEntry**
- **User** (1) — (many) **JournalEntry**
- **User** (1) — (many) **ChatLog**

Each entry table stores a foreign key to `User.id`, a timestamp, and its
domain-specific fields (mood score/label, journal content + sentiment, or chat
message + sender + sentiment).

## 4. Implementation

- **Language/Framework**: Python 3, Flask 3 (application factory pattern, Blueprints
  for modular routing).
- **ORM**: Flask-SQLAlchemy, with SQLite as the default zero-config database.
- **NLP**: NLTK's VADER SentimentIntensityAnalyzer, chosen for its strong
  performance on short, informal text (ideal for chat/journal entries) without
  requiring a large trained model or GPU.
- **Frontend**: Server-rendered Jinja2 templates with a custom CSS design system
  ("Mitra" visual identity — sage/indigo calming palette, Fraunces/Work Sans
  typography, a breathing-orb motif), and Chart.js for the mood-trend
  visualization.
- **Security**: Passwords hashed via Werkzeug's `generate_password_hash` /
  `check_password_hash`; session-based auth via Flask-Login; `SECRET_KEY`
  externalized via environment variable.

## 5. Testing

Automated smoke tests (`tests/test_app.py`, run via `pytest`) cover:
- Landing page renders successfully.
- Registration → login → dashboard redirect flow.
- Public accessibility of the Resources page.
- Sentiment analysis correctly classifies positive text and flags distress language.
- Chatbot correctly routes crisis-related and greeting messages to the right intent.

Manual testing was also performed across the mood tracker (logging entries,
verifying chart updates), the journal (verifying sentiment tagging and the
risk-flag flash message), and the chatbot (conversational flow across multiple
intents).

## 6. Results & Discussion

The resulting application successfully demonstrates:
- End-to-end user flow from registration through daily mood/journal logging to a
  visual weekly summary.
- Real-time sentiment classification of user-generated text with sub-second latency
  (VADER is a lexicon lookup, not a heavyweight model, so it runs efficiently on
  commodity hardware).
- A working distress-detection heuristic that reliably escalates crisis-related
  language to a supportive, resource-directing response — a critical safety feature
  for any mental-health-adjacent application.

**Limitations**: VADER and keyword-matching are inherently simpler than a trained
deep-learning sentiment/emotion classifier and can miss nuanced or sarcastic
language. The chatbot's rule-based intents cannot handle fully open-ended
conversation. These are acceptable trade-offs for an academic-scope project that
prioritizes transparency, explainability, and offline operation, and are explicitly
called out as future work.

## 7. Conclusion

Mitra demonstrates a practical, end-to-end implementation of an AI-based mental
health and wellness companion tailored to students, integrating conversational AI,
sentiment analysis, and mood/journal tracking into a cohesive, privacy-respecting
web application. While not a replacement for professional care, it illustrates how
lightweight NLP techniques can be applied responsibly to support student wellbeing
and proactively connect students to real help when needed.

## 8. Future Work

See README.md §8 for a full list, including: transformer/LLM-based chatbot
upgrade, supervised ML risk-classification model, push notification reminders,
counselor dashboards (with consent), and multilingual support.

## 9. References

1. Hutto, C.J. & Gilbert, E. (2014). *VADER: A Parsimonious Rule-based Model for
   Sentiment Analysis of Social Media Text.* Eighth International AAAI Conference
   on Weblogs and Social Media.
2. Fitzpatrick, K.K., Darcy, A., & Vierhile, M. (2017). *Delivering Cognitive
   Behavior Therapy to Young Adults With Symptoms of Depression and Anxiety Using a
   Fully Automated Conversational Agent (Woebot).* JMIR Mental Health.
3. Flask Documentation — https://flask.palletsprojects.com/
4. NLTK Documentation — https://www.nltk.org/
5. World Health Organization — Mental health of adolescents and young adults
   (general reference for background/motivation section).

---
*Prepared as an academic project submission on the topic: "AI-Based Mental Health &
Wellness Companion for Students."*

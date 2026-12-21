# Mitra — AI-Based Mental Health & Wellness Companion for Students

Mitra is a full-stack Flask web application built as an academic project on the
topic **"AI-Based Mental Health & Wellness Companion for Students."** It combines
a rule-based, sentiment-aware chatbot, a daily mood tracker, and a sentiment-analyzed
journal into one calm, student-facing wellness platform — with a crisis-support
layer that surfaces real help when needed.

> ⚠️ **Disclaimer**: This is a student/academic project, not a certified medical or
> psychological tool. It does not diagnose, treat, or replace professional mental
> health care. In an emergency, contact local emergency services or a crisis helpline.

---

## 1. Features

| Module | Description |
|---|---|
| **Authentication** | Secure registration/login using hashed passwords (Flask-Login + Werkzeug). |
| **AI Wellness Chatbot** | Hybrid rule-based + sentiment-aware conversational engine (`app/chatbot.py`) covering greetings, stress, anxiety, sleep, loneliness, motivation, gratitude, and crisis intents. |
| **Sentiment Analysis Engine** | NLTK VADER-based sentiment scoring (`app/sentiment.py`) applied to both chat messages and journal entries, plus a keyword-based distress/risk-flag heuristic. |
| **Mood Tracker** | 1–5 scale daily mood check-ins with optional notes, visualized as a 7-day trend line (Chart.js) on the dashboard. |
| **Journal** | Free-text journaling; each entry is automatically sentiment-scored and flagged if it contains language associated with acute distress. |
| **Resources Page** | Curated, general self-help and crisis-support guidance (counseling centers, helplines, grounding exercises, sleep hygiene, academic accommodations). |
| **Dashboard** | At-a-glance weekly summary: average mood, check-in count, flagged entries, mood trend chart, recent journal entries. |

## 2. Tech Stack

- **Backend**: Python 3.10+, Flask 3, Flask-SQLAlchemy, Flask-Login
- **Database**: SQLite (default, zero-config) — swappable via `DATABASE_URL`
- **NLP**: NLTK VADER Sentiment Analyzer
- **Frontend**: Jinja2 templates, vanilla CSS (custom design system), Chart.js for data viz
- **Testing**: Pytest

## 3. Project Structure

```
mental-health-companion/
├── app/
│   ├── __init__.py          # Flask application factory
│   ├── models.py            # SQLAlchemy models: User, MoodEntry, JournalEntry, ChatLog
│   ├── routes.py            # Blueprints: auth, main, mood, journal, chatbot, resources
│   ├── chatbot.py           # Rule-based + sentiment-aware chatbot engine
│   ├── sentiment.py         # NLTK VADER sentiment analysis + risk-flag heuristic
│   ├── static/
│   │   ├── css/style.css    # Custom design system (Mitra visual identity)
│   │   └── js/
│   └── templates/           # Jinja2 templates (base, dashboard, chatbot, journal, mood, resources, auth)
├── data/                    # Placeholder for any datasets used in ML extensions
├── docs/
│   └── PROJECT_REPORT.md    # Full academic project report (abstract → conclusion)
├── notebooks/
│   └── sentiment_model_training.ipynb  # Optional: train a custom ML sentiment classifier
├── tests/
│   └── test_app.py          # Pytest smoke tests (routes, sentiment, chatbot)
├── requirements.txt
├── run.py                   # Application entry point
├── .env.example
└── README.md
```

## 4. Setup & Installation

```bash
# 1. Clone / unzip the repository, then move into it
cd mental-health-companion

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app (NLTK's VADER lexicon downloads automatically on first run)
python run.py
```

Then open **http://127.0.0.1:5000** in your browser.

### Environment variables (optional)
Copy `.env.example` to `.env` and adjust `SECRET_KEY` / `DATABASE_URL` for production use.

## 5. Running Tests

```bash
pytest tests/
```

## 6. How the AI Components Work

### Chatbot (`app/chatbot.py`)
Incoming messages are matched against a curated intent dictionary (stress, anxiety,
sleep, loneliness, motivation, gratitude, greeting, goodbye, crisis) using keyword
matching. The matched intent is combined with a VADER sentiment score to select an
empathetic, context-appropriate reply. Messages matching crisis-related keywords —
or flagged by the distress heuristic — always trigger a supportive, help-seeking
response and a UI banner pointing to the Resources page.

### Sentiment Analysis (`app/sentiment.py`)
Uses NLTK's VADER (Valence Aware Dictionary and sEntiment Reasoner), a lexicon and
rule-based model tuned for short, informal text — a good fit for chat messages and
journal entries. Each text returns a compound score in [-1, 1], a Positive/Neutral/
Negative label, and a boolean `risk_flag` from keyword-based distress detection.

### Extending to a trained ML model
`notebooks/sentiment_model_training.ipynb` shows how to train a TF-IDF + Logistic
Regression (or Naive Bayes) classifier on a labeled mental-health text dataset as a
drop-in replacement for VADER — useful if your coursework requires demonstrating a
trained supervised model rather than a lexicon-based one.

## 7. Ethical Considerations

- All journal/chat data is stored per-user and never shared between accounts.
- The risk-flag system is a **heuristic**, not a clinical assessment — it exists only
  to proactively surface human-support resources, never to replace them.
- No real crisis-line numbers are hard-coded (they vary by country/region); the
  Resources page instructs students to look up the correct local number, and a real
  deployment should localize this properly.
- Passwords are hashed (never stored in plaintext) using Werkzeug's security utilities.

## 8. Future Work

- Replace keyword-intent chatbot with a fine-tuned transformer or LLM-API-based model.
- Add push/email reminders for daily check-ins.
- Add a supervised ML risk-classification model trained on labeled data (see notebook).
- Role-based access for campus counselors to (with consent) view aggregate, anonymized trends.
- Multilingual support for non-English-speaking student populations.

## 9. License

This project is provided for academic/educational purposes.

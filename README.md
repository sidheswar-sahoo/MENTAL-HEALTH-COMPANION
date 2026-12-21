# Mitra

*Mitra* means "friend" in Sanskrit. This is a small wellness companion for students: a place to check in with your mood, write things down, and talk to a chatbot when exams and deadlines get heavy.

I built it as a Flask web app for the topic **AI-Based Mental Health & Wellness Companion for Students**. It runs fully offline, so there are no API keys and no data leaves your machine.

> **Please note:** Mitra is a student project. It is not a medical tool and it can't diagnose anything. If you or someone you know is in danger, contact local emergency services or a crisis helpline.

## What's inside

- **Companion chat:** a chatbot that understands common student worries (stress, anxiety, sleep, loneliness, motivation) and replies according to how the message feels.
- **Mood tracker:** log how you feel on a 1 to 5 scale, with an optional note.
- **Journal:** write freely. Every entry gets a sentiment score automatically.
- **Dashboard:** your weekly average mood, a trend chart (Chart.js), recent entries and how many entries were flagged.
- **Crisis safety net:** if a message or journal entry contains distress language, Mitra shows a support banner and points to the Resources page instead of a normal reply.
- **Resources page:** general self-help tips and guidance on finding help locally.

## How it works

### The big picture

```mermaid
flowchart LR
    U["Student (browser)"] --> R["Flask routes"]
    R --> C["Chatbot engine"]
    R --> S["Sentiment engine - NLTK VADER"]
    C --> S
    R --> D[("SQLite database")]
    D --> R
    R --> U

    classDef green fill:#2e7d32,stroke:#1b5e20,color:#ffffff
    class U,R,C,S,D green
```

### What happens when you send a chat message

```mermaid
flowchart TD
    A["Student sends a message"] --> B["POST /chatbot/send"]
    B --> C["VADER scores the sentiment"]
    B --> D["Keyword matching finds the intent"]
    C --> E{"Crisis intent or distress keyword?"}
    D --> E
    E -- Yes --> F["Supportive help-seeking reply"]
    E -- No --> G{"Intent matched?"}
    G -- Yes --> H["Pick a reply for that intent"]
    G -- No --> I["Fallback reply, tuned to sentiment"]
    F --> J["Save both messages in ChatLog"]
    H --> J
    I --> J
    J --> K["Send JSON back to the page"]
    K --> L["Show chat bubble"]
    K --> M{"risk_flag true?"}
    M -- Yes --> N["Show crisis banner"]

    classDef green fill:#2e7d32,stroke:#1b5e20,color:#ffffff
    classDef warn fill:#c62828,stroke:#8e0000,color:#ffffff
    class A,B,C,D,G,H,I,J,K,L,M green
    class E,F,N warn
```

### What happens when you save a journal entry

```mermaid
sequenceDiagram
    actor S as Student
    participant R as Flask route
    participant N as Sentiment engine
    participant DB as SQLite

    S->>R: Submit journal entry
    R->>N: analyze_sentiment(text)
    N-->>R: label, compound score, risk_flag
    R->>DB: Save entry with sentiment and flag
    alt risk_flag is true
        R-->>S: Warning message pointing to Resources
    else normal entry
        R-->>S: Entry saved
    end
```

### Data model

```mermaid
erDiagram
    USER ||--o{ MOOD_ENTRY : logs
    USER ||--o{ JOURNAL_ENTRY : writes
    USER ||--o{ CHAT_LOG : has
    USER {
        int id
        string name
        string email
        string password_hash
    }
    MOOD_ENTRY {
        int mood_score
        string mood_label
        text note
    }
    JOURNAL_ENTRY {
        text content
        string sentiment_label
        float sentiment_score
        bool risk_flag
    }
    CHAT_LOG {
        text message
        string sender
        string sentiment_label
    }
```

## Tech stack

| Part | What I used |
|---|---|
| Backend | Python 3.10+, Flask 3, Flask-Login, Flask-SQLAlchemy |
| Database | SQLite (change it with `DATABASE_URL`) |
| NLP | NLTK VADER sentiment analyzer |
| Frontend | Jinja2 templates, plain CSS, Chart.js |
| Testing | Pytest |

## Run it locally

```bash
git clone https://github.com/<your-username>/mental-health-companion.git
cd mental-health-companion

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000. The VADER lexicon downloads by itself the first time.

For your own settings, copy `.env.example` to `.env` and change `SECRET_KEY` and `DATABASE_URL`.

Run the tests with:

```bash
pytest tests/
```

## Project structure

```
mental-health-companion/
├── app/
│   ├── __init__.py       # app factory
│   ├── models.py         # User, MoodEntry, JournalEntry, ChatLog
│   ├── routes.py         # auth, dashboard, mood, journal, chatbot, resources
│   ├── chatbot.py        # intent matching and replies
│   ├── sentiment.py      # VADER and the distress keyword check
│   ├── static/           # CSS
│   └── templates/        # Jinja2 pages
├── notebooks/            # optional: train an ML sentiment model
├── docs/                 # full project report
├── tests/                # smoke tests
├── run.py
└── requirements.txt
```

## Design choices and limits

- **Rule-based on purpose.** The chatbot uses keyword matching instead of a large language model, so it works offline and every reply is predictable. The trade-off is that it can't follow a long conversation.
- **The risk flag is a keyword list.** It exists only to point people toward human help. It can miss things and it can raise false alarms.
- **No helpline numbers are hard-coded.** They differ by country, so the Resources page tells students to look up their local one.
- **Passwords are hashed** with Werkzeug and each user only sees their own data.

## What I'd like to build next

- Replace the keyword chatbot with a trained classifier or an LLM
- Plug in the TF-IDF and Logistic Regression model from the notebook
- Daily check-in reminders
- Anonymous, opt-in trends for campus counselors
- Support for more languages

## License

Made for academic and learning purposes.

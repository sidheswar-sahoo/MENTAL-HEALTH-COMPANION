"""
Route definitions, organized as Flask Blueprints:
  - auth_bp      : register / login / logout
  - main_bp       : landing page + dashboard
  - mood_bp       : mood tracker (log + history + chart data)
  - journal_bp    : journaling with sentiment analysis
  - chatbot_bp    : AI wellness chatbot
  - resources_bp  : curated self-help & crisis resources
"""
from datetime import datetime, timedelta

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import User, MoodEntry, JournalEntry, ChatLog
from app.sentiment import analyze_sentiment
from app.chatbot import generate_reply

auth_bp = Blueprint("auth", __name__)
main_bp = Blueprint("main", __name__)
mood_bp = Blueprint("mood", __name__, url_prefix="/mood")
journal_bp = Blueprint("journal", __name__, url_prefix="/journal")
chatbot_bp = Blueprint("chatbot", __name__, url_prefix="/chatbot")
resources_bp = Blueprint("resources", __name__, url_prefix="/resources")


# ---------------------------------------------------------------- AUTH ----
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "danger")
            return redirect(url_for("auth.register"))

        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash("Account created successfully. Welcome!", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("main.dashboard"))

        flash("Invalid email or password.", "danger")
        return redirect(url_for("auth.login"))

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))


# ---------------------------------------------------------------- MAIN ----
@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("index.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    week_ago = datetime.utcnow() - timedelta(days=7)

    recent_moods = (
        MoodEntry.query.filter_by(user_id=current_user.id)
        .filter(MoodEntry.created_at >= week_ago)
        .order_by(MoodEntry.created_at.asc())
        .all()
    )
    recent_journals = (
        JournalEntry.query.filter_by(user_id=current_user.id)
        .order_by(JournalEntry.created_at.desc())
        .limit(5)
        .all()
    )

    avg_mood = round(sum(m.mood_score for m in recent_moods) / len(recent_moods), 2) if recent_moods else None
    risk_alerts = JournalEntry.query.filter_by(user_id=current_user.id, risk_flag=True).count()

    return render_template(
        "dashboard.html",
        recent_moods=recent_moods,
        recent_journals=recent_journals,
        avg_mood=avg_mood,
        risk_alerts=risk_alerts,
    )


# ---------------------------------------------------------------- MOOD ----
MOOD_LABELS = {1: "Very Low", 2: "Low", 3: "Neutral", 4: "Good", 5: "Great"}


@mood_bp.route("/", methods=["GET", "POST"])
@login_required
def mood_tracker():
    if request.method == "POST":
        score = int(request.form.get("mood_score", 3))
        note = request.form.get("note", "").strip()

        entry = MoodEntry(
            user_id=current_user.id,
            mood_score=score,
            mood_label=MOOD_LABELS.get(score, "Neutral"),
            note=note,
        )
        db.session.add(entry)
        db.session.commit()
        flash("Mood logged successfully.", "success")
        return redirect(url_for("mood.mood_tracker"))

    entries = (
        MoodEntry.query.filter_by(user_id=current_user.id)
        .order_by(MoodEntry.created_at.desc())
        .limit(30)
        .all()
    )
    return render_template("mood_tracker.html", entries=entries)


@mood_bp.route("/data")
@login_required
def mood_data():
    """JSON endpoint used by Chart.js on the dashboard."""
    entries = (
        MoodEntry.query.filter_by(user_id=current_user.id)
        .order_by(MoodEntry.created_at.asc())
        .limit(30)
        .all()
    )
    return jsonify(
        {
            "labels": [e.created_at.strftime("%b %d") for e in entries],
            "scores": [e.mood_score for e in entries],
        }
    )


# ------------------------------------------------------------- JOURNAL ----
@journal_bp.route("/", methods=["GET", "POST"])
@login_required
def journal():
    if request.method == "POST":
        content = request.form.get("content", "").strip()
        if content:
            result = analyze_sentiment(content)
            entry = JournalEntry(
                user_id=current_user.id,
                content=content,
                sentiment_label=result["label"],
                sentiment_score=result["compound"],
                risk_flag=result["risk_flag"],
            )
            db.session.add(entry)
            db.session.commit()

            if result["risk_flag"]:
                flash(
                    "We noticed some concerning language in your entry. Please consider "
                    "visiting the Resources page for support options.",
                    "warning",
                )
            else:
                flash("Journal entry saved.", "success")
        return redirect(url_for("journal.journal"))

    entries = (
        JournalEntry.query.filter_by(user_id=current_user.id)
        .order_by(JournalEntry.created_at.desc())
        .all()
    )
    return render_template("journal.html", entries=entries)


# ------------------------------------------------------------- CHATBOT ----
@chatbot_bp.route("/", methods=["GET"])
@login_required
def chat_page():
    history = (
        ChatLog.query.filter_by(user_id=current_user.id)
        .order_by(ChatLog.created_at.asc())
        .limit(50)
        .all()
    )
    return render_template("chatbot.html", history=history)


@chatbot_bp.route("/send", methods=["POST"])
@login_required
def chat_send():
    message = request.json.get("message", "").strip() if request.is_json else request.form.get("message", "").strip()
    if not message:
        return jsonify({"error": "Empty message"}), 400

    result = generate_reply(message)

    user_log = ChatLog(
        user_id=current_user.id, message=message, sender="user",
        sentiment_label=result["sentiment"]["label"],
    )
    bot_log = ChatLog(
        user_id=current_user.id, message=result["reply"], sender="bot",
        sentiment_label=None,
    )
    db.session.add_all([user_log, bot_log])
    db.session.commit()

    return jsonify(
        {
            "reply": result["reply"],
            "intent": result["intent"],
            "sentiment": result["sentiment"]["label"],
            "risk_flag": result["sentiment"]["risk_flag"] or result["intent"] == "crisis",
        }
    )


# ----------------------------------------------------------- RESOURCES ----
@resources_bp.route("/")
def resource_list():
    return render_template("resources.html")

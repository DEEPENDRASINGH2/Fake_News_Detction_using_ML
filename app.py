import os
import pickle
import re
import secrets
import time
from collections import deque
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from threading import Lock

from dotenv import load_dotenv
from flask import Flask, abort, redirect, render_template, request, session
from openai import OpenAIError
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from verification import verify

load_dotenv()
app = Flask(__name__)
app.config.update(SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
                  MAX_CONTENT_LENGTH=128_000, SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=os.getenv("HTTPS_ONLY") == "1")
LANGS = {"English": "en-US", "Hindi": "hi-IN", "Hinglish": "en-IN",
         "Japanese": "ja-JP", "French": "fr-FR", "Spanish": "es-ES"}
calls = deque()
lock = Lock()


@lru_cache(maxsize=1)
def models():
    folder = Path(__file__).parent / "model"
    # Only load the project's trusted local artifacts.
    with (folder / "fake_news_model.pkl").open("rb") as m, (folder / "vectorizer.pkl").open("rb") as v:
        return pickle.load(m), pickle.load(v)


def predict_local(news):
    cleaned = re.sub(r"[^a-zA-Z ]", "", news.lower())
    if not cleaned.strip():
        return "No English text to classify"
    model, vectorizer = models()
    features = vectorizer.transform([cleaned])
    if not features.nnz:
        return "No matching vocabulary"
    return "FAKE NEWS" if model.predict(features)[0] == 1 else "REAL NEWS"


def allowed(deep):
    now = time.monotonic()
    with lock:
        while calls and calls[0][0] <= now - 60:
            calls.popleft()
        if len(calls) >= 120 or sum(ip == request.remote_addr and (not deep or d)
                                    for _, ip, d in calls) >= (4 if deep else 20):
            return False
        calls.append((now, request.remote_addr, deep))
        return True


@lru_cache(maxsize=1)
def database():
    return MongoClient(os.environ["MONGODB_URI"], timeoutMS=3500)["truthlens"]


@app.before_request
def protect():
    session.setdefault("visitor", secrets.token_hex(24))
    session.setdefault("csrf", secrets.token_hex(24))
    if request.method == "POST" and request.form.get("csrf") != session["csrf"]:
        abort(400, "Session expired. Reload the home page and try again.")


@app.after_request
def headers(response):
    response.headers.update({
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
        "Content-Security-Policy": "default-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
    })
    return response


def page(**kwargs):
    return render_template("index.html", languages=LANGS, online=bool(os.getenv("OPENAI_API_KEY")),
                           storage=bool(os.getenv("MONGODB_URI")), **kwargs)


@app.get("/")
def home():
    return page(language="English")


@app.post("/predict")
def predict():
    news = request.form.get("news", "").strip()
    language = request.form.get("language", "English")
    mode = request.form.get("mode", "quick")
    if "\x00" in news or not 1 <= len(news) <= 12000 or language not in LANGS or mode not in ("quick", "deep"):
        return page(error="Enter 1–12,000 characters and choose a valid mode and language."), 400
    if not allowed(mode == "deep"):
        return page(error="Too many requests. Try again in a minute.", news=news, language=language), 429
    now = datetime.now(timezone.utc)
    result = dict(news=news, language=language, date=now.isoformat(timespec="seconds"), mode=mode)
    try:
        result["prediction"] = predict_local(news)
    except (OSError, ValueError, ImportError, pickle.UnpicklingError, EOFError, AttributeError):
        result["prediction"] = "Local model unavailable"
    error = None
    if mode == "deep":
        if not os.getenv("OPENAI_API_KEY"):
            error = "Deep Verification requires a server API key. Only the local scan ran."
        else:
            try:
                result["review"] = verify(news, language, now.date().isoformat())
            except (OpenAIError, ValueError, ImportError):
                error = "UNVERIFIED — verification failed or citations could not be validated. Try again later."
    if os.getenv("MONGODB_URI") and request.form.get("save") == "yes":
        try:
            database().reports.insert_one(dict(result, visitor=session["visitor"], error=error))
        except (PyMongoError, ValueError):
            error = (error or "") + " History unavailable. Report could not be saved."
    return page(**result, error=error)


@app.route("/history", methods=["GET", "POST"])
def history():
    if not os.getenv("MONGODB_URI"):
        abort(404)
    owner = {"visitor": session["visitor"]}
    try:
        reports = database().reports
        if request.method == "POST":
            reports.delete_many(owner)
            return redirect("/history", 303)
        return page(history=list(reports.find(owner).sort("_id", -1).limit(20)))
    except (PyMongoError, ValueError):
        return page(error="History unavailable. Try again later."), 503


@app.post("/feedback")
def feedback():
    rating = request.form.get("rating")
    if not os.getenv("MONGODB_URI") or rating not in ("useful", "unclear"):
        abort(400)
    if not allowed(False):
        abort(429)
    try:
        database().feedback.insert_one(dict(rating=rating, date=datetime.now(timezone.utc)))
        return page(message="Thank you for rating TruthLens.")
    except (PyMongoError, ValueError):
        return page(error="Feedback could not be saved."), 503


if __name__ == "__main__":
    app.run(debug=False)

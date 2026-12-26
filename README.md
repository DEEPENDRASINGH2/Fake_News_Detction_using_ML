# TruthLens AI · Fake News Detection

Quick Scan runs the original TF-IDF and Logistic Regression model locally.
Its FAKE NEWS / REAL NEWS labels describe patterns learned from training data.
They are not fact checks. Deep Verification separately analyzes the original
article with the OpenAI Responses API, web search and a structured claim review.
The local label never decides the web verdict.

## Windows PowerShell · Python 3.12

From the project root, with the original model directory present, run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env -NoClobber
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000/ in the browser. Python 3.11+ is required by
scikit-learn 1.8.0. Only load trusted pickle files. Keep the original
model/fake_news_model.pkl and model/vectorizer.pkl together.

## Optional configuration

Set values in the private .env file or host environment and restart Flask.
Never commit credentials.

- OPENAI_API_KEY enables billable Deep Verification. Set OPENAI_MODEL to
  override gpt-6.3-astra with a compatible model. Your API project needs
  model and web search access. Avoid submitting private text. Deep mode
  sends the article to OpenAI with store=False and may send queries to search.
- SECRET_KEY should be stable and random. Generate it with
  `python -c "import secrets; print(secrets.token_hex(32))"`.
- MONGODB_URI enables opt-in report storage in truthlens.reports and
  anonymous ratings in truthlens.feedback. Reports contain full article text.
  History shows the latest 20 per browser session. Delete all before clearing
  cookies. Losing the session prevents access but leaves data in MongoDB.
  For shared deployments configure database retention and access controls.
- Set HTTPS_ONLY=1 behind HTTPS. For a private Linux preview use
  `gunicorn --workers 1 --threads 4 --timeout 90 app:app` with a stable key.
  Before exposing paid endpoints publicly add access control, shared quotas
  and spending controls. In-memory throttling applies per process and remote
  address. A reverse proxy may cause multiple visitors to share a limit.

## Reading results

Deep mode works on the original text including dates and non-English scripts.
The language menu selects analysis language and browser voice where available.
Source links must match search tool URLs. URL matching cannot establish that a
source is reliable or supports the model's interpretation. Read linked evidence.
Insufficient evidence or a failed check is not proof of falsity. Use Print /
Save PDF to export the current report through the browser.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Tests exercise the bundled classifier, simulated OpenAI HTTP responses and
in-memory MongoDB. They require no paid calls. Before release, verify a live
search and save/delete cycle, then compare Quick Scan and Deep Verification
on dated, independently labeled examples. Record accuracy on comparable
labels, abstention rate, citation support, latency and cost separately.

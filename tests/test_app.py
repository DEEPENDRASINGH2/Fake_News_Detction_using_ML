import json

import httpx2
import mongomock
import pytest
import app
import verification

URL = "https://example.org/record"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("MONGODB_URI", raising=False)
    app.calls.clear()
    app.app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    c = app.app.test_client()
    c.get("/")
    return c


def post(c, path="/predict", **data):
    with c.session_transaction() as session:
        data["csrf"] = session["csrf"]
    return c.post(path, data=data)


def test_quick(client):
    result = post(client, news="The election was announced in Washington")
    assert result.status_code == 200
    assert b"REAL NEWS" in result.data or b"FAKE NEWS" in result.data
    assert b"No English text" in post(client, news="दिल्ली 2026").data
    assert b"<script>alert" not in post(client, news="<script>alert(1)</script>").data


def test_limits(client):
    assert client.post("/predict", data={"news": "example"}).status_code == 400
    assert post(client, news=" ").status_code == 400
    assert post(client, news="a"*12001).status_code == 400
    for _ in range(4):
        assert b"requires a server API key" in post(client, news="a", mode="deep").data
    assert post(client, news="a", mode="deep").status_code == 429


@pytest.mark.parametrize("url", [URL, "https://unlisted.example/", "javascript:alert(1)", None])
def test_sdk(client, monkeypatch, url):
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    article = "दिल्ली 2026"
    def handler(request):
        body = json.loads(request.content)
        assert article in body["input"][1]["content"]
        assert body["text"]["format"]["strict"]
        assert not body["store"]
        review = dict(main_claim="Event", verdict="SUPPORTED", summary="Summary",
                      claim_analysis=[dict(claim="Event", status="SUPPORTED",
                      evidence=[dict(url=url, finding="Record", relation="supports")] if url else [])],
                      explanation="Explanation", limitations="Limitations", headline_check="")
        return httpx2.Response(200, json=dict(id="resp_test", status="completed", object="response",
            output=[dict(type="web_search_call", id="ws_1", status="completed",
                         action=dict(type="search", query="event", sources=[dict(type="url", url=URL)])),
                    dict(type="message", role="assistant", status="completed", id="msg_1",
                         content=[dict(type="output_text", annotations=[], text=json.dumps(review))])]))
    sdk = verification.OpenAI(api_key="test-only", http_client=httpx2.Client(
        transport=httpx2.MockTransport(handler)))
    monkeypatch.setattr(verification, "OpenAI", lambda **kw: sdk)
    response = post(client, news=article, language="Hindi", mode="deep")
    assert response.status_code == 200
    if url == URL:
        assert b"SUPPORTED" in response.data and URL.encode() in response.data
    else:
        assert b"UNVERIFIED" in response.data and b"SUPPORTED" not in response.data


def test_history(client, monkeypatch):
    db = mongomock.MongoClient().truthlens
    monkeypatch.setenv("MONGODB_URI", "mock")
    monkeypatch.setattr(app, "database", lambda: db)
    post(client, news="Unsaved news")
    post(client, news="Private article", save="yes")
    assert db.reports.count_documents({}) == 1
    assert b"Private article" in client.get("/history").data
    assert b"Private article" not in app.app.test_client().get("/history").data
    assert post(client, "/history").status_code == 303
    assert db.reports.count_documents({}) == 0
    post(client, "/feedback", rating="useful")
    assert db.feedback.count_documents({}) == 1

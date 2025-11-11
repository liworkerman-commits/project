import json
from personal_ai_assistant.assistant import PersonalAIAssistant

class DummyResp:
    def __init__(self, status, data):
        self.status_code = status
        self._data = data
    def json(self): return self._data
    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception(f"HTTP {self.status_code}")

def test_fallback(monkeypatch):
    calls = {"n": 0}
    def fake_post(url, headers, data, timeout):
        calls["n"] += 1
        # Simulate first provider failing with 502, then success
        if calls["n"] == 1:
            return DummyResp(502, {})
        return DummyResp(200, {"choices":[{"message":{"content":"OK"}}]})
    import requests
    monkeypatch.setattr(requests, "post", fake_post)
    a = PersonalAIAssistant()
    assert a.ask("ping") == "OK"
    assert calls["n"] >= 2

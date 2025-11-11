
from personal_ai_assistant.conversation import ConversationHistory

def test_history_ttl():
    h = ConversationHistory(max_messages=3)
    for i in range(10):
        h.add("user", f"m{i}")
    msgs = [m.content for m in h.as_sequence()]
    assert msgs == ["m7","m8","m9"]

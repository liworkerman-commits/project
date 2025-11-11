
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Literal

MessageRole = Literal["system", "user", "assistant"]

@dataclass
class Message:
    role: MessageRole
    content: str

@dataclass
class ConversationHistory:
    messages: List[Message] = field(default_factory=list)
    max_messages: int = 20

    def add(self, role: MessageRole, content: str) -> None:
        self.messages.append(Message(role=role, content=content))
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]

    def as_sequence(self) -> List[Message]:
        return list(self.messages)

    def prune(self, keep: int | None = None) -> None:
        k = keep or self.max_messages
        if len(self.messages) > k:
            self.messages = self.messages[-k:]

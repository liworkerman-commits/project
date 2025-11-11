"""Conversation management utilities."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, List, Literal, Sequence

MessageRole = Literal["system", "user", "assistant"]


@dataclass
class Message:
    """Single chat message."""

    role: MessageRole
    content: str


@dataclass
class ConversationHistory:
    """Holds the chronological conversation history."""

    messages: List[Message] = field(default_factory=list)

    def add(self, role: MessageRole, content: str) -> None:
        self.messages.append(Message(role=role, content=content))

    def extend(self, messages: Iterable[Message]) -> None:
        self.messages.extend(messages)

    def as_sequence(self) -> Sequence[Message]:
        return tuple(self.messages)

    def system_prompt(self, prompt: str) -> None:
        self.messages = [message for message in self.messages if message.role != "system"]
        self.messages.insert(0, Message(role="system", content=prompt))


__all__ = ["ConversationHistory", "Message", "MessageRole"]

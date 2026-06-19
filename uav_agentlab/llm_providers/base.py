from __future__ import annotations

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    def generate_mission_json(self, prompt: str) -> str:
        raise NotImplementedError

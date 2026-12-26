from typing import Protocol


class AIAdapter(Protocol):
    async def generate(self, prompt: str) -> dict[str, object]: ...


class FakeAIAdapter:
    async def generate(self, prompt: str) -> dict[str, object]:
        if not prompt.strip():
            raise ValueError("A prompt is required.")
        return {"draft": prompt, "requires_confirmation": True}

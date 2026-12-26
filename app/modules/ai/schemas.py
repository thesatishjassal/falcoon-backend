from pydantic import BaseModel, Field


class AIDraftRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=8000)


class AIDraftResponse(BaseModel):
    draft: dict[str, object]
    requires_confirmation: bool = True

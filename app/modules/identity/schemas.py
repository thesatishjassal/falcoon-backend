from datetime import datetime
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    name: str = Field(min_length=1, max_length=160)
    coach_slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", min_length=2, max_length=80)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
    role: str
    email_verified_at: datetime | None


class AuthResponse(BaseModel):
    user: UserResponse


class EmailTokenRequest(BaseModel):
    token: str = Field(min_length=20, max_length=4096)


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirmRequest(BaseModel):
    token: str = Field(min_length=20, max_length=4096)
    password: str = Field(min_length=12, max_length=128)


class MessageResponse(BaseModel):
    message: str


class WebsiteKeyCreate(BaseModel):
    allowed_domains: list[str] = Field(min_length=1, max_length=20)

    @field_validator("allowed_domains")
    @classmethod
    def normalize_domains(cls, domains: list[str]) -> list[str]:
        normalized: list[str] = []
        for value in domains:
            parsed = urlsplit(value if "://" in value else f"//{value}")
            host = parsed.hostname
            if (
                host is None
                or parsed.path not in ("", "/")
                or parsed.query
                or parsed.fragment
                or "*" in host
            ):
                raise ValueError("Provide a hostname or origin without a path.")
            normalized.append(host.lower())
        if len(set(normalized)) != len(normalized):
            raise ValueError("Domains must be unique.")
        return normalized


class WebsiteKeyResponse(BaseModel):
    id: str
    allowed_domains: list[str]
    revoked_at: datetime | None


class WebsiteKeyCreatedResponse(WebsiteKeyResponse):
    website_key: str

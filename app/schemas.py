from pydantic import BaseModel, EmailStr, Field, field_validator
import re

class Register(BaseModel):
    email: str = Field(max_length=120)
    full_name: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=8, max_length=128)
    @field_validator("email")
    @classmethod
    def _email(cls, v):
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", v.lower()):
            raise ValueError("Enter a valid email address")
        return v.lower()
    @field_validator("password")
    @classmethod
    def _pw(cls, v):
        if not (re.search(r"[A-Za-z]", v) and re.search(r"\d", v)):
            raise ValueError("Password must contain letters and digits")
        return v

class Login(BaseModel):
    email: str
    password: str

class PredictIn(BaseModel):
    text: str | None = Field(default=None, max_length=1000)
    symptoms: list[str] = Field(default_factory=list, max_length=40)
    language: str = Field(default="auto", max_length=16)

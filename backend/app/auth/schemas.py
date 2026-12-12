"""Request and response models of the auth module, named as in api/openapi.yaml."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

# bcrypt uses only the first 72 bytes of a password and bcrypt 5 refuses longer ones.
PASSWORD_MAX_BYTES = 72


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)

    username: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_.-]+$")
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, value: str) -> str:
        if len(value.encode()) > PASSWORD_MAX_BYTES:
            raise ValueError(f"must be at most {PASSWORD_MAX_BYTES} bytes")
        return value


class Token(BaseModel):
    accessToken: str  # noqa: N815 (name from the API contract)


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=1)


class UserOut(BaseModel):
    id: int
    username: str


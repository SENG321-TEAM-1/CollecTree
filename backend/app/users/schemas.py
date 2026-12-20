"""Response models of the users module, named as in api/openapi.yaml."""

from pydantic import BaseModel


class PublicProfileOut(BaseModel):
    id: int
    username: str
    itemCount: int  # noqa: N815

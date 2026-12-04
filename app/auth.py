from dataclasses import dataclass
import hmac
import os
from fastapi import Header, HTTPException


@dataclass(frozen=True)
class Identity:
    role: str


def authenticate(authorization: str = Header(default="")) -> Identity:
    token = authorization.removeprefix("Bearer ")
    for env, role in [("ADMIN_TOKEN", "admin"), ("ANALYST_TOKEN", "analyst"), ("API_TOKEN", "app")]:
        expected = os.environ.get(env, "")
        if len(expected) >= 24 and hmac.compare_digest(token.encode("utf-8"), expected.encode("utf-8")):
            return Identity(role)
    raise HTTPException(401, "Authentication required")


def analyst(identity: Identity) -> str:
    if identity.role not in ("admin", "analyst"):
        raise HTTPException(403, "Analyst access required")
    return identity.role

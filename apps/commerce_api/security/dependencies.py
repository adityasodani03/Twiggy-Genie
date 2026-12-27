
import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from sqlalchemy import select

from apps.commerce_api.database.connection import SessionLocal
from apps.commerce_api.models import User

from apps.commerce_api.security.jwt import decode_access_token


bearer_scheme = HTTPBearer(
    auto_error=False
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    )
):

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    try:
        payload = decode_access_token(
            credentials.credentials
        )

        user_id = payload.get("sub")

        if not user_id:
            raise unauthorized

    except jwt.InvalidTokenError:
        raise unauthorized

    except (ValueError, TypeError):
        raise unauthorized

    with SessionLocal() as db:

        user = db.scalar(
            select(User).where(
                User.id == user_id,
                User.is_active.is_(True)
            )
        )

        if user is None:
            raise unauthorized

        return user

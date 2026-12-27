
from fastapi import APIRouter, Depends

from apps.commerce_api.models import User
from apps.commerce_api.security.dependencies import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.get("/me")
def get_my_account(
    current_user: User = Depends(get_current_user)
):

    return {
        "user_id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "is_active": current_user.is_active
    }

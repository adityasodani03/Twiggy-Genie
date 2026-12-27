
import secrets
import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from apps.commerce_api.database.connection import SessionLocal

from apps.commerce_api.models import (
    User,
    UserProfile,
    Allergen,
    UserAllergen
)

from apps.commerce_api.schemas.auth import (
    EvaluationProfile,
    TokenResponse
)

from apps.commerce_api.security.password import hash_password
from apps.commerce_api.security.jwt import create_access_token

from apps.commerce_api.config import settings


router = APIRouter(
    prefix="/eval",
    tags=["Evaluation"]
)


@router.post(
    "/token",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED
)
def create_evaluation_token(
    profile: EvaluationProfile
):

    # Normalize allergen names and remove duplicates.
    allergen_names = sorted({
        name.strip().lower()
        for name in profile.allergens
        if name.strip()
    })

    user_id = str(uuid.uuid4())

    # Evaluation users receive unique internal email addresses.
    email = f"eval-{user_id}@twiggy.local"

    # Generate a random password that is never disclosed.
    random_password = secrets.token_urlsafe(32)

    password_hash_value = hash_password(
        random_password
    )

    try:

        with SessionLocal.begin() as db:

            # Validate allergen names against MySQL.
            allergen_records = db.scalars(
                select(Allergen).where(
                    Allergen.name.in_(allergen_names)
                )
            ).all()

            allergen_map = {
                item.name: item
                for item in allergen_records
            }

            unknown_allergens = (
                set(allergen_names) - set(allergen_map)
            )

            if unknown_allergens:

                raise HTTPException(
                    status_code=422,
                    detail={
                        "message": "Unknown allergen values",
                        "invalid_allergens": sorted(
                            unknown_allergens
                        )
                    }
                )

            # Create evaluation user.
            user = User(
                id=user_id,
                name="Evaluation User",
                email=email,
                password_hash=password_hash_value,
                is_active=True
            )

            db.add(user)
            db.flush()

            # Save dietary profile.
            user_profile = UserProfile(
                user_id=user.id,
                city=profile.city,
                diet=profile.diet,
                default_budget=profile.budget
            )

            db.add(user_profile)

            # Save user allergen preferences.
            user_allergens = [
                UserAllergen(
                    user_id=user.id,
                    allergen_id=allergen_map[name].id
                )
                for name in allergen_names
            ]

            db.add_all(user_allergens)

        # The transaction has committed successfully.
        access_token = create_access_token(user_id)

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=(
                settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )
        )

    except HTTPException:
        raise

    except Exception:
        # Do not expose internal database errors to clients.
        raise HTTPException(
            status_code=500,
            detail="Unable to create evaluation user"
        )

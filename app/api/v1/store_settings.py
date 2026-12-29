from fastapi import APIRouter, Depends, status

from app.core.dependencies import require_admin
from app.models.user import User
from app.repositories.store_setting_repository import StoreSettingRepository
from app.schemas.store_setting import ThemeResponse, ThemeUpdate

THEME_KEY = "theme"

router = APIRouter(
    prefix="/settings",
    tags=["Store Settings"],
)


@router.get(
    "/theme",
    response_model=ThemeResponse,
    status_code=status.HTTP_200_OK,
)
def get_theme():
    return ThemeResponse(theme=StoreSettingRepository().get_value(THEME_KEY))


@router.put(
    "/theme",
    response_model=ThemeResponse,
    status_code=status.HTTP_200_OK,
)
def update_theme(payload: ThemeUpdate, _: User = Depends(require_admin)):
    StoreSettingRepository().set_value(THEME_KEY, payload.theme)
    return ThemeResponse(theme=payload.theme)

from typing import Optional

from pydantic import BaseModel, Field


class ThemeUpdate(BaseModel):
    # The storefront owns the list of themes, so only the ID format is checked here.
    theme: str = Field(..., max_length=50, pattern=r"^[a-z][a-z0-9-]*$")


class ThemeResponse(BaseModel):
    # None until an admin picks a theme; the storefront then uses its own default.
    theme: Optional[str] = None

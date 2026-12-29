from typing import Optional

from sqlalchemy import select

from app.database.session import SessionManager
from app.models.store_setting import StoreSetting


class StoreSettingRepository:
    def __init__(self):
        self.db = SessionManager()

    def get_value(self, key: str) -> Optional[str]:
        with self.db.session() as s:
            return s.execute(
                select(StoreSetting.value).where(StoreSetting.key == key)
            ).scalar_one_or_none()

    def set_value(self, key: str, value: str) -> None:
        with self.db.session() as s:
            setting = s.execute(
                select(StoreSetting).where(StoreSetting.key == key)
            ).scalar_one_or_none()
            if setting:
                setting.value = value
            else:
                s.add(StoreSetting(key=key, value=value))

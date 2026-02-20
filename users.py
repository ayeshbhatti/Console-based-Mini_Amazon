"""
users.py
User registration + login with password hashing (bonus).
"""
from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass
from typing import Dict, List, Optional

from storage import Storage


@dataclass
class User:
    username: str
    password_hash: str
    salt: str
    is_admin: bool = False


class UserManager:
    USERS_FILE = "users.json"

    def __init__(self, storage: Storage) -> None:
        self.storage = storage
        self._ensure_admin_user()

    def _ensure_admin_user(self) -> None:
        """
        Create a default admin account on first run.
        Username: admin
        Password: admin123
        """
        users = self._load_raw()
        if any(u.get("username") == "admin" for u in users):
            return
        salt = secrets.token_hex(16)
        pwd_hash = self._hash_password("admin123", salt)
        users.append(
            {
                "username": "admin",
                "password_hash": pwd_hash,
                "salt": salt,
                "is_admin": True,
            }
        )
        self._save_raw(users)

    def _load_raw(self) -> List[Dict]:
        return self.storage.read_json(self.USERS_FILE, default=[])

    def _save_raw(self, users: List[Dict]) -> None:
        self.storage.write_json(self.USERS_FILE, users)

    def _hash_password(self, password: str, salt: str) -> str:
        # SHA-256(password + salt)
        return hashlib.sha256((password + salt).encode("utf-8")).hexdigest()

    def username_exists(self, username: str) -> bool:
        users = self._load_raw()
        return any(u["username"].lower() == username.lower() for u in users)

    def register(self, username: str, password: str) -> bool:
        username = username.strip()
        if not username:
            raise ValueError("Username cannot be empty.")
        if self.username_exists(username):
            raise ValueError("Username already exists.")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters.")

        users = self._load_raw()
        salt = secrets.token_hex(16)
        pwd_hash = self._hash_password(password, salt)
        users.append(
            {
                "username": username,
                "password_hash": pwd_hash,
                "salt": salt,
                "is_admin": False,
            }
        )
        self._save_raw(users)
        return True

    def authenticate(self, username: str, password: str) -> Optional[User]:
        username = username.strip()
        users = self._load_raw()
        for u in users:
            if u["username"].lower() == username.lower():
                salt = u.get("salt", "")
                stored_hash = u.get("password_hash", "")
                if stored_hash == self._hash_password(password, salt):
                    return User(
                        username=u["username"],
                        password_hash=stored_hash,
                        salt=salt,
                        is_admin=bool(u.get("is_admin", False)),
                    )
                return None
        return None

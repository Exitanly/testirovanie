"""Модуль авторизации и регистрации (учебный).

ТЗ: docs/TZ_v2_auth.md
"""
import hashlib
import logging
import os
import time
from dataclasses import dataclass

logger = logging.getLogger("auth")

MAX_ATTEMPTS = 3
LOCK_SECONDS = 15 * 60


@dataclass
class User:
    login: str
    salt: str
    password_hash: str
    failed_attempts: int = 0
    locked_until: float = 0.0


@dataclass
class AuthResult:
    success: bool
    code: str
    message: str


class InMemoryUserStorage:
    """Имитация базы пользователей."""

    def __init__(self):
        self._users = {}

    def get(self, login):
        return self._users.get(login)

    def save(self, user):
        self._users[user.login] = user

    def exists(self, login):
        return login in self._users


class AuthService:
    def __init__(self, storage, clock=time.time):
        self.storage = storage
        self.clock = clock

    def _hash(self, password, salt):
        return hashlib.sha256((salt + (password or "")).encode("utf-8")).hexdigest()

    def register(self, login, password):
        if not login or len(login) < 3 or len(login) > 20:
            return AuthResult(False, "INVALID_LOGIN", "Логин должен содержать от 3 до 20 символов")
        for ch in login:
            if not (ch.isalnum() or ch == "_"):
                return AuthResult(False, "INVALID_LOGIN", "Логин может содержать только буквы, цифры и _")
        if self.storage.exists(login):
            return AuthResult(False, "LOGIN_TAKEN", "Логин уже занят")
        if password and len(password) < 8:
            return AuthResult(False, "WEAK_PASSWORD", "Пароль должен содержать не менее 8 символов")
        salt = os.urandom(8).hex()
        user = User(login, salt, self._hash(password, salt))
        self.storage.save(user)
        logger.info("зарегистрирован пользователь %s", login)
        return AuthResult(True, "OK", "Регистрация выполнена")

    def login(self, login, password):
        if not login:
            return AuthResult(False, "EMPTY_FIELDS", "Введите логин и пароль")
        user = self.storage.get(login)
        if user is None:
            logger.warning("вход: пользователь %s не найден", login)
            return AuthResult(False, "USER_NOT_FOUND", "Пользователь не найден")
        now = self.clock()
        if user.locked_until > now:
            return AuthResult(False, "ACCOUNT_LOCKED", "Аккаунт заблокирован. Повторите попытку позже")
        if self._hash(password, user.salt) != user.password_hash:
            user.failed_attempts += 1
            logger.warning("вход: неверный пароль для %s (попыток: %s)", login, user.failed_attempts)
            if user.failed_attempts > MAX_ATTEMPTS:
                user.locked_until = now + LOCK_SECONDS
                self.storage.save(user)
                return AuthResult(False, "ACCOUNT_LOCKED", "Аккаунт заблокирован. Повторите попытку позже")
            self.storage.save(user)
            return AuthResult(False, "WRONG_PASSWORD", "Неверный пароль")
        logger.info("вход: %s успешно", login)
        return AuthResult(True, "OK", "Вход выполнен")

import hashlib
import os
import re
import time
from dataclasses import dataclass


MAX_ATTEMPTS = 3
LOCK_SECONDS = 15 * 60
LOGIN_PATTERN = re.compile(r"[A-Za-z0-9_]{3,20}")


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
    def __init__(self):
        self._users = {}

    def get(self, login):
        return self._users.get(login)

    def save(self, user):
        user.login = user.login.lower()
        self._users[user.login] = user

    def exists(self, login):
        return login in self._users


class AuthService:
    def __init__(self, storage, clock=time.time):
        self.storage = storage
        self.clock = clock

    def _hash(self, password, salt):
        return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()

    def register(self, login, password):
        if login is None or login == "" or password is None or password == "":
            return AuthResult(False, "EMPTY_FIELDS", "Введите логин и пароль")

        if not isinstance(login, str) or LOGIN_PATTERN.fullmatch(login) is None:
            return AuthResult(
                False,
                "INVALID_LOGIN",
                "Логин должен содержать от 3 до 20 символов: латинские буквы, цифры и _"
            )

        if len(password) < 8:
            return AuthResult(
                False,
                "WEAK_PASSWORD",
                "Пароль должен содержать не менее 8 символов"
            )

        normalized_login = login.lower()

        if self.storage.exists(normalized_login):
            return AuthResult(False, "LOGIN_TAKEN", "Логин уже занят")

        salt = os.urandom(8).hex()
        user = User(
            login=normalized_login,
            salt=salt,
            password_hash=self._hash(password, salt)
        )

        self.storage.save(user)

        return AuthResult(True, "OK", "Регистрация выполнена")

    def login(self, login, password):
        if login is None or login == "" or password is None or password == "":
            return AuthResult(False, "EMPTY_FIELDS", "Введите логин и пароль")

        normalized_login = login.lower() if isinstance(login, str) else login
        user = self.storage.get(normalized_login)

        if user is None:
            return AuthResult(
                False,
                "INVALID_CREDENTIALS",
                "Неверный логин или пароль"
            )

        now = self.clock()

        if user.locked_until > now:
            return AuthResult(
                False,
                "ACCOUNT_LOCKED",
                "Аккаунт заблокирован. Повторите попытку позже"
            )

        if user.locked_until and now >= user.locked_until:
            user.locked_until = 0.0
            user.failed_attempts = 0

        if self._hash(password, user.salt) != user.password_hash:
            user.failed_attempts += 1

            if user.failed_attempts >= MAX_ATTEMPTS:
                user.locked_until = now + LOCK_SECONDS
                self.storage.save(user)

                return AuthResult(
                    False,
                    "ACCOUNT_LOCKED",
                    "Аккаунт заблокирован. Повторите попытку позже"
                )

            self.storage.save(user)

            return AuthResult(
                False,
                "INVALID_CREDENTIALS",
                "Неверный логин или пароль"
            )

        user.failed_attempts = 0
        self.storage.save(user)

        return AuthResult(True, "OK", "Вход выполнен")

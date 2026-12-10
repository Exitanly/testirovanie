"""Вариант 2. Авторизация и регистрация. Тесты студента.

Запуск: python -m pytest tests/test_v2_auth.py -v
"""
import unittest
from unittest import mock

from src.v2_auth.auth_service import AuthService, InMemoryUserStorage


class FakeClock:
    """Управляемые часы: меняйте .now, чтобы «перематывать» время."""

    def __init__(self, now=1_000_000.0):
        self.now = now

    def __call__(self):
        return self.now


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.storage = InMemoryUserStorage()
        self.svc = AuthService(self.storage, clock=self.clock)

    def test_register_and_login(self):     # пример готового теста
        self.assertTrue(self.svc.register("john_doe", "Secret123").success)
        self.assertTrue(self.svc.login("john_doe", "Secret123").success)

    def test_taken_login_with_mock_storage(self):   # пример теста с моком
        storage = mock.Mock()
        storage.exists.return_value = True
        result = AuthService(storage).register("john", "Secret123")
        self.assertFalse(result.success)
        storage.save.assert_not_called()

    # TODO: пустые поля, несуществующий пользователь, неверный пароль,
    #       блокировка после неудачных попыток и её снятие через 15 минут (FakeClock),
    #       сброс счётчика, регистр логина, заглушка (stub) хранилища через mock.Mock
    #       (при проверке вызовов не забывайте про побочные эффекты)


if __name__ == "__main__":
    unittest.main()

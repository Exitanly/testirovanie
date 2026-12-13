import hashlib
import unittest
from unittest import mock

from src.v2_auth.auth_service import AuthService, InMemoryUserStorage


class FakeClock:
    def __init__(self, now=1_000_000.0):
        self.now = now

    def __call__(self):
        return self.now


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.storage = InMemoryUserStorage()
        self.service = AuthService(self.storage, clock=self.clock)

    def register_user(self, login="john_doe", password="Secret123"):
        result = self.service.register(login, password)
        self.assertTrue(result.success)
        return self.storage.get(login)

    def fail_login_three_times(self, login="john_doe"):
        for _ in range(3):
            result = self.service.login(login, "WrongPassword")
        return result

    def test_register_success(self):
        result = self.service.register("john_doe", "Secret123")
        self.assertTrue(result.success)
        self.assertEqual(result.code, "OK")
        self.assertIsNotNone(self.storage.get("john_doe"))

    def test_register_empty_login_returns_empty_fields(self):
        result = self.service.register("", "Secret123")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "EMPTY_FIELDS")

    def test_register_none_login_returns_empty_fields(self):
        result = self.service.register(None, "Secret123")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "EMPTY_FIELDS")

    def test_register_empty_password_returns_empty_fields(self):
        result = self.service.register("john_doe", "")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "EMPTY_FIELDS")

    def test_register_none_password_returns_empty_fields(self):
        result = self.service.register("john_doe", None)
        self.assertFalse(result.success)
        self.assertEqual(result.code, "EMPTY_FIELDS")

    def test_register_empty_fields_have_priority_over_invalid_login(self):
        result = self.service.register("ab", "")
        self.assertEqual(result.code, "EMPTY_FIELDS")

    def test_register_login_shorter_than_three_characters_is_invalid(self):
        result = self.service.register("ab", "Secret123")
        self.assertEqual(result.code, "INVALID_LOGIN")

    def test_register_login_longer_than_twenty_characters_is_invalid(self):
        result = self.service.register("a" * 21, "Secret123")
        self.assertEqual(result.code, "INVALID_LOGIN")

    def test_register_cyrillic_login_is_invalid(self):
        result = self.service.register("пользователь", "Secret123")
        self.assertEqual(result.code, "INVALID_LOGIN")

    def test_register_non_ascii_latin_lookalike_is_invalid(self):
        result = self.service.register("jöhn_doe", "Secret123")
        self.assertEqual(result.code, "INVALID_LOGIN")

    def test_register_login_with_hyphen_is_invalid(self):
        result = self.service.register("john-doe", "Secret123")
        self.assertEqual(result.code, "INVALID_LOGIN")

    def test_register_login_with_underscore_and_digits_is_valid(self):
        result = self.service.register("user_123", "Secret123")
        self.assertTrue(result.success)
        self.assertEqual(result.code, "OK")

    def test_invalid_login_has_priority_over_weak_password(self):
        result = self.service.register("ab", "123")
        self.assertEqual(result.code, "INVALID_LOGIN")

    def test_weak_password_is_rejected(self):
        result = self.service.register("john_doe", "1234567")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "WEAK_PASSWORD")

    def test_password_with_eight_characters_is_accepted(self):
        result = self.service.register("john_doe", "12345678")
        self.assertTrue(result.success)
        self.assertEqual(result.code, "OK")

    def test_weak_password_has_priority_over_existing_login(self):
        self.register_user("john_doe")
        result = self.service.register("john_doe", "123")
        self.assertEqual(result.code, "WEAK_PASSWORD")

    def test_existing_login_is_rejected_case_insensitively(self):
        self.register_user("Admin")
        result = self.service.register("admin", "Secret456")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "LOGIN_TAKEN")

    def test_registered_login_is_stored_in_lowercase(self):
        result = self.service.register("John_Doe", "Secret123")
        self.assertTrue(result.success)
        self.assertIsNotNone(self.storage.get("john_doe"))
        self.assertIsNone(self.storage.get("John_Doe"))

    def test_password_is_stored_as_salted_sha256_hash(self):
        self.service.register("john_doe", "Secret123")
        user = self.storage.get("john_doe")
        expected_hash = hashlib.sha256(
            (user.salt + "Secret123").encode("utf-8")
        ).hexdigest()
        self.assertEqual(user.password_hash, expected_hash)
        self.assertNotEqual(user.password_hash, "Secret123")

    def test_each_user_receives_a_distinct_salt(self):
        with mock.patch(
            "src.v2_auth.auth_service.os.urandom",
            side_effect=[b"\\x01" * 8, b"\\x02" * 8],
        ):
            self.service.register("john_doe", "Secret123")
            self.service.register("jane_doe", "Secret123")
        first_user = self.storage.get("john_doe")
        second_user = self.storage.get("jane_doe")
        self.assertNotEqual(first_user.salt, second_user.salt)

    def test_register_uses_storage_exists_and_save(self):
        storage = mock.Mock(spec=InMemoryUserStorage)
        storage.exists.return_value = False
        service = AuthService(storage, clock=self.clock)
        result = service.register("john_doe", "Secret123")
        self.assertTrue(result.success)
        storage.exists.assert_called_once_with("john_doe")
        storage.save.assert_called_once()

    def test_invalid_registration_does_not_save_user(self):
        storage = mock.Mock(spec=InMemoryUserStorage)
        service = AuthService(storage, clock=self.clock)
        result = service.register("ab", "Secret123")
        self.assertFalse(result.success)
        storage.exists.assert_not_called()
        storage.save.assert_not_called()

    def test_taken_login_does_not_save_user(self):
        storage = mock.Mock(spec=InMemoryUserStorage)
        storage.exists.return_value = True
        service = AuthService(storage, clock=self.clock)
        result = service.register("john_doe", "Secret123")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "LOGIN_TAKEN")
        storage.save.assert_not_called()

    def test_login_success(self):
        self.register_user()
        result = self.service.login("john_doe", "Secret123")
        self.assertTrue(result.success)
        self.assertEqual(result.code, "OK")

    def test_login_empty_login_returns_empty_fields(self):
        self.register_user()
        result = self.service.login("", "Secret123")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "EMPTY_FIELDS")

    def test_login_none_login_returns_empty_fields(self):
        self.register_user()
        result = self.service.login(None, "Secret123")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "EMPTY_FIELDS")

    def test_login_empty_password_returns_empty_fields(self):
        user = self.register_user()
        result = self.service.login("john_doe", "")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "EMPTY_FIELDS")
        self.assertEqual(user.failed_attempts, 0)

    def test_login_none_password_returns_empty_fields(self):
        user = self.register_user()
        result = self.service.login("john_doe", None)
        self.assertFalse(result.success)
        self.assertEqual(result.code, "EMPTY_FIELDS")
        self.assertEqual(user.failed_attempts, 0)

    def test_unknown_login_returns_invalid_credentials(self):
        result = self.service.login("unknown_user", "Secret123")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "INVALID_CREDENTIALS")
        self.assertEqual(result.message, "Неверный логин или пароль")

    def test_wrong_password_returns_invalid_credentials(self):
        self.register_user()
        result = self.service.login("john_doe", "WrongPassword")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "INVALID_CREDENTIALS")
        self.assertEqual(result.message, "Неверный логин или пароль")

    def test_unknown_login_and_wrong_password_have_identical_responses(self):
        self.register_user()
        unknown_result = self.service.login("unknown_user", "Secret123")
        wrong_password_result = self.service.login("john_doe", "WrongPassword")
        self.assertEqual(unknown_result.code, wrong_password_result.code)
        self.assertEqual(unknown_result.message, wrong_password_result.message)

    def test_login_is_case_insensitive(self):
        self.register_user()
        result = self.service.login("JOHN_DOE", "Secret123")
        self.assertTrue(result.success)
        self.assertEqual(result.code, "OK")

    def test_successful_login_resets_failed_attempt_counter(self):
        user = self.register_user()
        user.failed_attempts = 2
        result = self.service.login("john_doe", "Secret123")
        self.assertTrue(result.success)
        self.assertEqual(user.failed_attempts, 0)

    def test_first_two_failed_attempts_do_not_lock_account(self):
        user = self.register_user()
        first_result = self.service.login("john_doe", "WrongPassword")
        second_result = self.service.login("john_doe", "WrongPassword")
        self.assertNotEqual(first_result.code, "ACCOUNT_LOCKED")
        self.assertNotEqual(second_result.code, "ACCOUNT_LOCKED")
        self.assertEqual(user.failed_attempts, 2)

    def test_third_failed_attempt_locks_account(self):
        self.register_user()
        result = self.fail_login_three_times()
        user = self.storage.get("john_doe")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "ACCOUNT_LOCKED")
        self.assertEqual(user.locked_until, self.clock.now + 900)

    def test_lock_duration_is_exactly_nine_hundred_seconds(self):
        self.register_user()
        result = self.fail_login_three_times()
        user = self.storage.get("john_doe")
        self.assertEqual(result.code, "ACCOUNT_LOCKED")
        self.assertEqual(user.locked_until - self.clock.now, 900)

    def test_correct_password_is_rejected_during_lock(self):
        user = self.register_user()
        user.locked_until = self.clock.now + 900
        result = self.service.login("john_doe", "Secret123")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "ACCOUNT_LOCKED")

    def test_account_unlocks_when_lock_period_expires(self):
        user = self.register_user()
        user.locked_until = self.clock.now + 900
        user.failed_attempts = 3
        self.clock.now += 900
        result = self.service.login("john_doe", "Secret123")
        self.assertTrue(result.success)
        self.assertEqual(result.code, "OK")
        self.assertEqual(user.failed_attempts, 0)

    def test_account_unlocks_at_exact_lock_boundary(self):
        user = self.register_user()
        user.locked_until = self.clock.now + 900
        user.failed_attempts = 3
        self.clock.now += 900
        result = self.service.login("john_doe", "Secret123")
        self.assertTrue(result.success)
        self.assertEqual(result.code, "OK")
        self.assertEqual(user.failed_attempts, 0)

    def test_failed_attempt_after_expiration_starts_new_counter(self):
        user = self.register_user()
        user.locked_until = self.clock.now + 900
        user.failed_attempts = 3
        self.clock.now += 900
        result = self.service.login("john_doe", "WrongPassword")
        self.assertEqual(result.code, "INVALID_CREDENTIALS")
        self.assertEqual(user.failed_attempts, 1)

    def test_unknown_login_does_not_create_or_lock_user(self):
        result = self.service.login("unknown_user", "WrongPassword")
        self.assertFalse(result.success)
        self.assertEqual(result.code, "INVALID_CREDENTIALS")
        self.assertEqual(self.storage._users, {})

    def test_login_uses_storage_get(self):
        storage = mock.Mock(spec=InMemoryUserStorage)
        storage.get.return_value = None
        service = AuthService(storage, clock=self.clock)
        result = service.login("unknown_user", "Secret123")
        self.assertEqual(result.code, "INVALID_CREDENTIALS")
        storage.get.assert_called_once_with("unknown_user")
        storage.save.assert_not_called()


if __name__ == "__main__":
    unittest.main()

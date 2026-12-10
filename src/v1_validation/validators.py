"""Модуль валидации пользовательских данных (учебный).

ТЗ: docs/TZ_v1_validation.md
Функции: validate_email, validate_phone, normalize_phone, validate_password.
"""
import logging
import re

logger = logging.getLogger("validators")


class ValidationResult:
    def __init__(self, ok, errors=None):
        self.ok = ok
        self.errors = errors if errors else []

    def __bool__(self):
        return self.ok

    def __repr__(self):
        return "ValidationResult(ok=%s, errors=%s)" % (self.ok, self.errors)


def validate_email(email):
    errors = []
    # пустое значение не проверяем
    if not email:
        logger.debug("email пустой")
        return ValidationResult(True, errors)
    pattern = r"^[\w.+%-]+@[\w-]+(\.[\w-]+)*$"
    if re.match(pattern, email) is None:
        errors.append("Неверный формат e-mail")
    if errors:
        logger.warning("email %s не прошёл проверку: %s", email, errors)
        return ValidationResult(False, errors)
    logger.info("email %s ок", email)
    return ValidationResult(True, errors)


def validate_phone(phone):
    errors = []
    cleaned = phone.replace(" ", "").replace("-", "")
    if not re.match(r"^(\+7|8)\d{9,10}$", cleaned):
        errors.append("Неверный формат телефона")
    if errors:
        logger.warning("телефон %s не прошёл проверку: %s", phone, errors)
        return ValidationResult(False, errors)
    logger.info("телефон %s ок", phone)
    return ValidationResult(True, errors)


def normalize_phone(phone):
    """Приводит номер к виду +7XXXXXXXXXX. Для неверного номера -> ValueError."""
    digits = ""
    for ch in phone:
        if ch.isdigit() or ch == "+":
            digits += ch
    if digits.startswith("8"):
        digits = "+7" + digits[1:]
    if not re.match(r"^\+7\d{10}$", digits):
        raise ValueError("Неверный номер телефона")
    return digits


def validate_password(password):
    errors = []
    if len(password) <= 8:
        errors.append("Пароль должен содержать от 8 до 64 символов")
    if len(password) >= 64:
        errors.append("Пароль должен содержать от 8 до 64 символов")
    has_upper = False
    has_digit = False
    has_special = False
    for ch in password:
        if ch.isupper():
            has_upper = True
        if ch.isdigit():
            has_digit = True
        if ch in "!@#$%^&*()-+=":
            has_special = True
    if not has_upper:
        errors.append("Пароль должен содержать заглавную букву")
    if not has_digit:
        errors.append("Пароль должен содержать цифру")
    if not has_special:
        errors.append("Пароль должен содержать спецсимвол")
    if " " in password:
        errors.append("Пароль не должен содержать пробелов")
    if errors:
        logger.warning("пароль не прошёл проверку: %s", errors)
        return ValidationResult(False, errors)
    logger.info("пароль ок")
    return ValidationResult(True, errors)

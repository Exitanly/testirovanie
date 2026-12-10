"""Вариант 1. Модуль валидации. Тесты студента.

Запуск: python -m pytest tests/test_v1_validation.py -v
        (или: python -m unittest tests.test_v1_validation -v)
"""
import unittest

from src.v1_validation.validators import validate_email, validate_phone, normalize_phone, validate_password


class EmailTests(unittest.TestCase):
    def test_valid_email(self):          # пример готового теста
        self.assertTrue(validate_email("user@example.com").ok)

    # TODO: неверный формат, пустая строка, None, пробелы по краям,
    #       граничная длина локальной части (64/65) и всего адреса (254/255)


class PhoneTests(unittest.TestCase):
    def test_valid_phone(self):
        self.assertTrue(validate_phone("+79123456789").ok)

    # TODO: разделители, ровно 10 цифр после кода, None, normalize_phone


class PasswordTests(unittest.TestCase):
    def test_valid_password(self):
        self.assertTrue(validate_password("Passw0rd!").ok)

    # TODO: граничная длина 7/8/64/65, отсутствие каждого класса символов, пробельные символы


if __name__ == "__main__":
    unittest.main()

"""Вариант 6. Бронирование переговорных комнат. Тесты студента.

Запуск: python -m pytest tests/test_v6_booking.py -v
"""
import unittest
from datetime import datetime

from src.v6_booking.booking import BookingService, BookingError

NOW = datetime(2026, 12, 7, 12, 0)      # «текущее» время в тестах фиксировано


def at(hour, minute=0, day=8):
    return datetime(2026, 12, day, hour, minute)


class BookingTests(unittest.TestCase):
    def setUp(self):
        self.svc = BookingService(clock=lambda: NOW)

    def test_simple_booking(self):      # пример готового теста
        booking = self.svc.book("R101", "ivan", at(10), at(11))
        self.assertEqual(booking.room_id, "R101")
        self.assertFalse(self.svc.is_available("R101", at(10), at(11)))

    def test_unknown_room(self):
        with self.assertRaises(BookingError):
            self.svc.book("NOPE", "ivan", at(10), at(11))

    # TODO: пересечения (частичные, вложенные, совпадающие), соседние интервалы,
    #       границы длительности (14/15 минут, 4 часа), прошлое, рабочие часы, отмена брони


if __name__ == "__main__":
    unittest.main()

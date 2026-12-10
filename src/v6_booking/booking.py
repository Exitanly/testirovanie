"""Модуль бронирования переговорных комнат (учебный).

ТЗ: docs/TZ_v6_booking.md
"""
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta

logger = logging.getLogger("booking")

ROOMS = ["R101", "R102", "R201"]
WORK_START = 8
WORK_END = 22
MIN_MINUTES = 15
MAX_HOURS = 4


class BookingError(Exception):
    pass


@dataclass
class Booking:
    id: int
    room_id: str
    user: str
    start: datetime
    end: datetime


class BookingService:
    def __init__(self, clock=datetime.now):
        self.clock = clock
        self.bookings = []
        self._next_id = 1

    def is_available(self, room_id, start, end):
        for b in self.bookings:
            if b.room_id != room_id:
                continue
            if start >= b.start and start < b.end:
                return False
            if end >= b.start and end <= b.end:
                return False
        return True

    def book(self, room_id, user, start, end):
        if room_id not in ROOMS:
            raise BookingError("Комната не найдена")
        if end < start:
            raise BookingError("Время окончания раньше времени начала")
        duration = end - start
        if duration > timedelta(hours=MAX_HOURS):
            raise BookingError("Максимальная длительность брони - 4 часа")
        now = self.clock()
        if start.date() < now.date():
            raise BookingError("Нельзя бронировать в прошлом")
        if start.hour < WORK_START or start.hour >= WORK_END:
            raise BookingError("Вне рабочих часов (08:00-22:00)")
        if not self.is_available(room_id, start, end):
            raise BookingError("Комната занята на выбранное время")
        b = Booking(self._next_id, room_id, user, start, end)
        self._next_id += 1
        self.bookings.append(b)
        logger.info("бронь %s: %s %s-%s", b.id, room_id, start, end)
        return b

    def cancel(self, booking_id):
        for i in range(len(self.bookings)):
            if self.bookings[i].id == booking_id:
                del self.bookings[i]
                return True
        raise KeyError(booking_id)

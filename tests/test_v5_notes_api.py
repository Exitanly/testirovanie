"""Вариант 5. REST API заметок. Интеграционные тесты студента.

Сервер поднимается на свободном порту в отдельном потоке. Запуск:
python -m pytest tests/test_v5_notes_api.py -v
"""
import http.client
import json
import threading
import unittest

from src.v5_notes_api import notes_api


class NotesApiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = notes_api.create_server("127.0.0.1", 0)     # порт 0 = любой свободный
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        notes_api.reset()           # чистое состояние перед каждым тестом

    def call(self, method, path, body=None):
        """Возвращает (статус, разобранный JSON или None)."""
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        payload = json.dumps(body) if body is not None else None
        conn.request(method, path, body=payload, headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        data = resp.read()
        conn.close()
        return resp.status, (json.loads(data) if data else None)


class NotesApiTests(NotesApiTestCase):
    def test_list_is_empty_at_start(self):       # пример готового теста
        self.assertEqual(self.call("GET", "/notes"), (200, []))

    # TODO: POST (201, 400), GET по id (200, 404, 400), PUT (200, 400, 404), DELETE (204, 404),
    #       405 для неподдерживаемых методов, границы длины title


if __name__ == "__main__":
    unittest.main()

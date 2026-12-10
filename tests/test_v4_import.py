"""Вариант 4. Импорт CSV/JSON. Тесты студента.

Запуск: python -m pytest tests/test_v4_import.py -v
Готовые файлы лежат в testdata/ (создаются скриптом testdata/generate_testdata.py);
для своих сценариев создавайте временные файлы через tempfile.
"""
import os
import tempfile
import unittest

from src.v4_import.importer import import_csv, import_json, ImportFileError

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "testdata")


class CsvTests(unittest.TestCase):
    def test_good_file(self):       # пример готового теста
        result = import_csv(os.path.join(DATA, "good.csv"))
        self.assertEqual(len(result.records), 3)
        self.assertEqual(result.errors, [])

    def test_temporary_file(self):  # пример работы с временным файлом (фикстура)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "one.csv")
            with open(path, "w", encoding="utf-8") as f:
                f.write("id,name,price,quantity,category\n1,Чай,20,2,Еда\n")
            self.assertEqual(len(import_csv(path).records), 1)

    # TODO: пустой файл, BOM, неверная кодировка, пустые строки, некорректные числа,
    #       отсутствующие столбцы, проверка логирования (self.assertLogs("importer", "WARNING"))


class JsonTests(unittest.TestCase):
    def test_good_file(self):
        self.assertEqual(len(import_json(os.path.join(DATA, "good.json")).records), 2)

    # TODO: битый JSON, корень-объект, пропущенные поля, нечисловая цена


if __name__ == "__main__":
    unittest.main()

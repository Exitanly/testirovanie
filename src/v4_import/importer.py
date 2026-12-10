"""Парсер и импорт данных из CSV/JSON (учебный).

ТЗ: docs/TZ_v4_import.md
"""
import csv
import json
import logging
from dataclasses import dataclass

logger = logging.getLogger("importer")


class ImportFileError(Exception):
    """Файл невозможно прочитать целиком (кодировка, структура, пустой файл)."""


@dataclass
class Product:
    id: int
    name: str
    price: float
    quantity: int
    category: str = ""


@dataclass
class RowError:
    line: int
    message: str


class ImportResult:
    def __init__(self):
        self.records = []
        self.errors = []


def import_csv(path):
    result = ImportResult()
    with open(path, encoding="utf-8") as f:
        content = f.read()
    lines = content.splitlines()
    if len(lines) == 0:
        return result
    reader = csv.reader(lines)
    header = next(reader)
    if header != ["id", "name", "price", "quantity", "category"]:
        raise ImportFileError("Неверные заголовки")
    line_no = 0
    for row in reader:
        line_no += 1
        if len(row) != 5:
            result.errors.append(RowError(line_no, "Неверное число полей"))
            continue
        try:
            pid = int(row[0])
            price = float(row[2])
            qty = int(row[3])
        except Exception:
            continue
        if row[1] == "":
            result.errors.append(RowError(line_no, "Пустое название"))
            continue
        result.records.append(Product(pid, row[1], price, qty, row[4]))
    logger.info("импортировано %s записей, ошибок %s", len(result.records), len(result.errors))
    return result


def import_json(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    result = ImportResult()
    i = 0
    for item in data:
        try:
            result.records.append(
                Product(item["id"], item["name"], float(item["price"]), int(item["quantity"]), item.get("category", ""))
            )
        except KeyError as e:
            logger.error("запись %s: нет поля %s", i, e)
            result.errors.append(RowError(i, "Нет поля %s" % e))
        i += 1
    logger.info("импортировано %s записей, ошибок %s", len(result.records), len(result.errors))
    return result

"""Генерирует тестовые файлы для варианта 4. Запуск: python testdata/generate_testdata.py"""
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
H = "id,name,price,quantity,category\n"


def w(name, data):
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(os.path.join(D, name), mode, **({} if mode == "wb" else {"encoding": "utf-8"})) as f:
        f.write(data)


w("good.csv", H + "1,Молоко,59.90,10,Еда\n2,Хлеб,40,5,Еда\n3,Ручка,15.5,100,Канцелярия\n")
w("partial_bad.csv", H + "1,Молоко,59.90,10,Еда\nabc,Хлеб,40,5,Еда\n3,,15.5,100,Канцелярия\n4,Сыр,-10,3,Еда\n5,Чай,20,2.5,Еда\n6,Кофе,99,1\n7,Сахар,45,8,Еда\n")
w("blank_lines.csv", H + "\n1,Молоко,59.90,10,Еда\n\n\n2,Хлеб,40,5,Еда\n\n")
w("comma_decimal.csv", H + '1,Молоко,"59,90",10,Еда\n')
w("reordered_header.csv", "name,id,quantity,price\nМолоко,1,10,59.9\nХлеб,2,5,40\n")
w("missing_column.csv", "id,name,price\n1,Молоко,59.9\n")
w("header_only.csv", H)
w("empty.csv", "")
w("bom.csv", (H + "1,Молоко,59.90,10,Еда\n").encode("utf-8-sig"))
w("cp1251.csv", (H + "1,Молоко,59.90,10,Еда\n").encode("cp1251"))

good = [
    {"id": 1, "name": "Молоко", "price": 59.9, "quantity": 10, "category": "Еда"},
    {"id": 2, "name": "Хлеб", "price": 40, "quantity": 5},
]
w("good.json", json.dumps(good, ensure_ascii=False, indent=2))
bad = good + [
    {"id": 3, "name": "Чай"},
    {"id": 4, "name": "Кофе", "price": "abc", "quantity": 1},
    {"id": 5, "name": "Сахар", "price": 45, "quantity": 2.5},
    "не объект",
]
w("partial_bad.json", json.dumps(bad, ensure_ascii=False, indent=2))
w("broken.json", '[{"id": 1, "name": "Молоко", ')
w("root_object.json", json.dumps({"id": 1, "name": "Молоко"}, ensure_ascii=False))
w("empty.json", "")
w("bom.json", json.dumps(good, ensure_ascii=False).encode("utf-8-sig"))
print("Файлы созданы в", D)

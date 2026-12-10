"""Вариант 3. Корзина интернет-магазина. Тесты студента.

Запуск: python -m pytest tests/test_v3_cart.py -v
"""
import unittest

from src.v3_cart.cart import calculate_order


def item(price, qty=1):
    return {"name": "товар", "price": price, "qty": qty}


class CartTests(unittest.TestCase):
    def test_small_order_pays_delivery(self):     # пример готового теста
        result = calculate_order([item(100, 2)])
        self.assertEqual(result["subtotal"], 200)
        self.assertEqual(result["discount"], 0)
        self.assertEqual(result["delivery"], 300)
        self.assertEqual(result["total"], 500)

    # TODO: матрица классов эквивалентности и границ (999.99 / 1000 / 4999.99 / 5000 / 9999.99 / 10000),
    #       пороги бесплатной доставки, пустая корзина, неверное количество/цена, округление до копеек
    #       Подсказка: self.subTest(...) позволяет прогнать таблицу значений в одном тесте.


if __name__ == "__main__":
    unittest.main()

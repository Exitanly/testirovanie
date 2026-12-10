"""Корзина интернет-магазина: расчёт итоговой стоимости (учебный).

ТЗ: docs/TZ_v3_cart.md
"""


def calculate_order(items):
    """items: список словарей {"name": str, "price": float, "qty": int}.

    Возвращает словарь: subtotal, discount, delivery, total.
    """
    subtotal = 0
    for it in items:
        subtotal = subtotal + it["price"] * it["qty"]

    discount_percent = 0
    if subtotal > 1000:
        if subtotal >= 5000:
            if subtotal > 10000:
                discount_percent = 15
            else:
                discount_percent = 10
        else:
            discount_percent = 5

    discount = subtotal * discount_percent / 100
    after = subtotal - discount

    delivery = 300
    if subtotal >= 3000:
        delivery = 0

    total = after + delivery
    return {
        "subtotal": round(subtotal, 2),
        "discount": round(discount, 2),
        "delivery": delivery,
        "total": round(total, 2),
    }

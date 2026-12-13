"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

# Знижка за кількість: рядок замовлення від 10 штук дешевшає на 5%.
BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

# Пороги суми замовлення для знижок за типом клієнта.
MEDIUM_ORDER_THRESHOLD = 500
LARGE_ORDER_THRESHOLD = 1000

# Знижки за типом клієнта: (для сум понад 500, для сум понад 1000).
CUSTOMER_DISCOUNTS = {
    "regular": (0.05, 0.1),
    "vip": (0.1, 0.15),
    "staff": (0.15, 0.2),
}

# Промокоди.
WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT_AMOUNT = 50

# Доставка: (ціна для малого замовлення, ціна понад поріг). Для "local" вона 0.
DELIVERY_THRESHOLD = 800
DELIVERY_PRICES = {
    "national": (60, 0),
    "international": (150, 100),
}


def _items_total(items):
    total = 0
    for item in items:
        if item["quantity"] <= 0 or item["price"] <= 0:
            continue
        line = item["price"] * item["quantity"]
        if item["quantity"] >= BULK_QUANTITY:
            line = line - line * BULK_DISCOUNT
        total = total + line
    return total


def _apply_customer_discount(total, customer_type):
    rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if rates is None:
        return total
    medium_rate, large_rate = rates
    if total > LARGE_ORDER_THRESHOLD:
        return total - total * large_rate
    if total > MEDIUM_ORDER_THRESHOLD:
        return total - total * medium_rate
    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        return total - SPRING_DISCOUNT_AMOUNT
    return total


def _delivery_cost(total, region):
    if region == "local":
        return 0
    zone = "national" if region == "national" else "international"
    small_price, large_price = DELIVERY_PRICES[zone]
    return large_price if total > DELIVERY_THRESHOLD else small_price


def calculate_order_total(items, customer_type, promo_code, region):
    total = _items_total(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total = total + _delivery_cost(total, region)
    total = max(total, 0)
    return round(total, 2)

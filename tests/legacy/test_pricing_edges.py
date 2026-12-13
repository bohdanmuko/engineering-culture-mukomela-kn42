"""Тести на межові випадки `calculate_order_total`.

Тестується тільки публічна функція: після рефакторингу чи підміни модуля
ці тести мають працювати без змін. Очікувані числа пораховані вручну.
"""

from legacy.pricing import calculate_order_total

# Тип клієнта, якого немає в таблиці знижок: знижка за сумою не діє, і межі
# доставки перевіряються на чистій сумі.
NO_DISCOUNT = "guest"


def item(price, quantity):
    return {"price": price, "quantity": quantity}


# --- порожні та некоректні позиції ---


def test_empty_order_costs_nothing_for_local_delivery():
    assert calculate_order_total([], "regular", None, "local") == 0.0


def test_empty_order_still_pays_national_delivery():
    assert calculate_order_total([], "regular", None, "national") == 60.0


def test_item_with_zero_quantity_is_ignored():
    items = [item(100, 0), item(40, 1)]

    assert calculate_order_total(items, "regular", None, "local") == 40.0


def test_item_with_negative_quantity_is_ignored():
    items = [item(100, -2), item(40, 1)]

    assert calculate_order_total(items, "regular", None, "local") == 40.0


def test_item_with_negative_price_is_ignored():
    items = [item(-100, 2), item(50, 1)]

    assert calculate_order_total(items, "regular", None, "local") == 50.0


def test_item_with_zero_price_is_ignored():
    items = [item(0, 5), item(50, 1)]

    assert calculate_order_total(items, "regular", None, "local") == 50.0


def test_single_item_with_quantity_one():
    assert calculate_order_total([item(80, 1)], "regular", None, "local") == 80.0


def test_lines_are_summed():
    items = [item(100, 1), item(200, 2)]

    assert calculate_order_total(items, "regular", None, "local") == 500.0


# --- знижка за кількість ---


def test_nine_items_do_not_get_the_bulk_discount():
    assert calculate_order_total([item(10, 9)], "regular", None, "local") == 90.0


def test_ten_items_get_five_percent_bulk_discount():
    assert calculate_order_total([item(10, 10)], "regular", None, "local") == 95.0


def test_bulk_discount_applies_to_its_own_line_only():
    items = [item(10, 10), item(10, 3)]

    assert calculate_order_total(items, "regular", None, "local") == 125.0


# --- знижка за типом клієнта: межі сум ---


def test_regular_total_of_exactly_500_has_no_discount():
    assert calculate_order_total([item(500, 1)], "regular", None, "local") == 500.0


def test_regular_total_above_500_gets_five_percent():
    assert calculate_order_total([item(600, 1)], "regular", None, "local") == 570.0


def test_regular_total_of_exactly_1000_still_gets_only_five_percent():
    assert calculate_order_total([item(1000, 1)], "regular", None, "local") == 950.0


def test_regular_total_above_1000_gets_ten_percent():
    assert calculate_order_total([item(1200, 1)], "regular", None, "local") == 1080.0


def test_vip_total_above_500_gets_ten_percent():
    assert calculate_order_total([item(600, 1)], "vip", None, "local") == 540.0


def test_vip_total_above_1000_gets_fifteen_percent():
    assert calculate_order_total([item(1200, 1)], "vip", None, "local") == 1020.0


def test_staff_total_above_500_gets_fifteen_percent():
    assert calculate_order_total([item(600, 1)], "staff", None, "local") == 510.0


def test_staff_total_above_1000_gets_twenty_percent():
    assert calculate_order_total([item(1200, 1)], "staff", None, "local") == 960.0


def test_vip_total_of_exactly_500_has_no_discount():
    assert calculate_order_total([item(500, 1)], "vip", None, "local") == 500.0


def test_vip_small_order_has_no_discount():
    assert calculate_order_total([item(100, 1)], "vip", None, "local") == 100.0


def test_vip_total_of_exactly_1000_still_gets_only_ten_percent():
    assert calculate_order_total([item(1000, 1)], "vip", None, "local") == 900.0


def test_staff_total_of_exactly_500_has_no_discount():
    assert calculate_order_total([item(500, 1)], "staff", None, "local") == 500.0


def test_staff_small_order_has_no_discount():
    assert calculate_order_total([item(100, 1)], "staff", None, "local") == 100.0


def test_staff_total_of_exactly_1000_still_gets_only_fifteen_percent():
    assert calculate_order_total([item(1000, 1)], "staff", None, "local") == 850.0


def test_regular_total_of_1001_gets_ten_percent():
    assert calculate_order_total([item(1001, 1)], "regular", None, "local") == 900.9


def test_vip_total_of_501_gets_ten_percent():
    assert calculate_order_total([item(501, 1)], "vip", None, "local") == 450.9


def test_vip_total_of_1001_gets_fifteen_percent():
    assert calculate_order_total([item(1001, 1)], "vip", None, "local") == 850.85


def test_staff_total_of_501_gets_fifteen_percent():
    assert calculate_order_total([item(501, 1)], "staff", None, "local") == 425.85


def test_staff_total_of_1001_gets_twenty_percent():
    assert calculate_order_total([item(1001, 1)], "staff", None, "local") == 800.8


def test_unknown_customer_type_gets_no_discount():
    assert calculate_order_total([item(1200, 1)], "guest", None, "local") == 1200.0


# --- промокоди ---


def test_welcome_promo_takes_five_percent():
    assert calculate_order_total([item(200, 1)], "regular", "WELCOME", "local") == 190.0


def test_welcome_promo_applies_after_customer_discount():
    # 600 - 10% (vip) = 540, потім ще -5% = 513
    assert calculate_order_total([item(600, 1)], "vip", "WELCOME", "local") == 513.0


def test_spring_promo_takes_fifty_above_300():
    assert calculate_order_total([item(400, 1)], "regular", "SPRING", "local") == 350.0


def test_spring_promo_works_at_301():
    assert calculate_order_total([item(301, 1)], "regular", "SPRING", "local") == 251.0


def test_spring_promo_does_nothing_at_exactly_300():
    assert calculate_order_total([item(300, 1)], "regular", "SPRING", "local") == 300.0


def test_unknown_promo_code_does_nothing():
    assert calculate_order_total([item(400, 1)], "regular", "BAD", "local") == 400.0


def test_promo_codes_are_case_sensitive():
    assert calculate_order_total([item(400, 1)], "regular", "spring", "local") == 400.0


# --- доставка ---


def test_local_delivery_is_always_free():
    assert calculate_order_total([item(100, 1)], "regular", None, "local") == 100.0


def test_national_delivery_costs_sixty_at_exactly_800():
    items = [item(800, 1)]

    assert calculate_order_total(items, NO_DISCOUNT, None, "national") == 860.0


def test_national_delivery_is_free_above_800():
    items = [item(801, 1)]

    assert calculate_order_total(items, NO_DISCOUNT, None, "national") == 801.0


def test_international_delivery_costs_150_at_exactly_800():
    items = [item(800, 1)]

    assert calculate_order_total(items, NO_DISCOUNT, None, "international") == 950.0


def test_international_delivery_costs_100_above_800():
    items = [item(801, 1)]

    assert calculate_order_total(items, NO_DISCOUNT, None, "international") == 901.0


def test_unknown_region_is_treated_as_international():
    assert calculate_order_total([item(100, 1)], "regular", None, "mars") == 250.0


def test_delivery_is_decided_after_customer_discount():
    # 850 - 10% (vip) = 765, а це не більше 800, тож доставка 60
    assert calculate_order_total([item(850, 1)], "vip", None, "national") == 825.0


def test_delivery_is_decided_after_promo_discount():
    # 850 - 5% = 807.5, SPRING: 757.5, не більше 800, тож доставка 60
    items = [item(850, 1)]

    assert calculate_order_total(items, "regular", "SPRING", "national") == 817.5


# --- округлення ---


def test_total_is_rounded_to_two_decimals():
    assert calculate_order_total([item(0.1, 3)], "regular", None, "local") == 0.3

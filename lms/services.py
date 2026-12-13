"""Сервисные функции взаимодействия со Stripe.

Все обращения к стороннему сервису собраны здесь. Функции возвращают
простые структуры (id, ссылки, статусы), которые использует View.
"""

import requests
from django.conf import settings

STRIPE_API_URL = "https://api.stripe.com/v1"


class StripeError(Exception):
    """Ошибка при обращении к Stripe с человекочитаемым сообщением."""


def _headers():
    return {"Authorization": f"Bearer {settings.STRIPE_API_KEY}"}


def _check_response(response):
    if response.status_code != 200:
        message = response.json().get("error", {}).get("message", "неизвестная ошибка Stripe")
        raise StripeError(message)


def create_stripe_product(course):
    """Создаёт продукт в Stripe по названию курса. Возвращает product_id."""
    response = requests.post(
        f"{STRIPE_API_URL}/products",
        headers=_headers(),
        data={"name": course.title},
    )
    _check_response(response)
    return response.json()["id"]


def create_stripe_price(course, product_id):
    """Создаёт цену в Stripe. Сумма передаётся в копейках (×100)."""
    amount_kopecks = int(course.price * 100)
    response = requests.post(
        f"{STRIPE_API_URL}/prices",
        headers=_headers(),
        data={
            "unit_amount": amount_kopecks,
            "currency": "rub",
            "product": product_id,
        },
    )
    _check_response(response)
    return response.json()["id"]


def create_stripe_checkout_session(price_id, success_url, cancel_url):
    """Создаёт сессию оплаты. Возвращает session_id и ссылку на оплату."""
    response = requests.post(
        f"{STRIPE_API_URL}/checkout/sessions",
        headers=_headers(),
        data={
            "mode": "payment",
            "line_items[0][price]": price_id,
            "line_items[0][quantity]": 1,
            "success_url": success_url,
            "cancel_url": cancel_url,
        },
    )
    _check_response(response)
    data = response.json()
    return {"session_id": data["id"], "payment_url": data["url"]}


def retrieve_stripe_session(session_id):
    """Получает статус сессии оплаты из Stripe (Session Retrieve)."""
    response = requests.get(
        f"{STRIPE_API_URL}/checkout/sessions/{session_id}",
        headers=_headers(),
    )
    _check_response(response)
    data = response.json()
    return {
        "session_id": data["id"],
        "payment_status": data.get("payment_status"),  # paid / unpaid
        "status": data.get("status"),  # complete / open / expired
    }
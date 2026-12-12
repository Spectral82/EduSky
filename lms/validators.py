from urllib.parse import urlparse

from django.core.exceptions import ValidationError

ALLOWED_HOSTS = ("youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be")


def validate_youtube_url(value):
    """Валидатор: разрешает только ссылки на youtube.com."""
    parsed = urlparse(value)
    host = (parsed.netloc or "").lower()
    if host not in ALLOWED_HOSTS:
        raise ValidationError(
            "Разрешены только ссылки на youtube.com. "
            f"Получен домен: «{host or 'неизвестный'}»."
        )
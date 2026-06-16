"""Журнал событий безопасности (аудит доступа)."""
from __future__ import annotations

from django.db import models


class AccessAuditLog(models.Model):
    """Запись о событии аутентификации или доступа к узлу."""

    class EventType(models.TextChoices):
        LOGIN_OK = "login_ok", "Успешный вход"
        LOGIN_FAIL = "login_fail", "Неудачный вход"
        LOGOUT = "logout", "Выход"
        SESSION_EXPIRED = "session_expired", "Истекла сессия (неактивность)"
        SESSION_ABSOLUTE = "session_absolute", "Истекла сессия (макс. время)"
        NODE_OK = "node_ok", "Доступ к узлу разрешён"
        NODE_FAIL = "node_fail", "Доступ к узлу запрещён"
        LOGIN_LOCKED = "login_locked", "Блокировка входа (rate limit)"

    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    event_type = models.CharField(max_length=32, choices=EventType.choices, db_index=True)
    login = models.CharField(max_length=128, blank=True)
    role = models.CharField(max_length=16, blank=True)
    node = models.CharField(max_length=32, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    detail = models.CharField(max_length=512, blank=True)

    class Meta:
        ordering = ["-timestamp"]
        verbose_name = "запись аудита доступа"
        verbose_name_plural = "журнал аудита доступа"

    def __str__(self) -> str:
        return f"{self.timestamp:%Y-%m-%d %H:%M} {self.event_type} {self.login or '—'}"

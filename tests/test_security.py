"""Tests for session security and login rate limiting."""
from __future__ import annotations

import time
from unittest.mock import patch

from django.http import HttpResponse
from django.test import Client, RequestFactory, TestCase, override_settings

from tasks.login_guard import clear_login_attempts, is_login_locked, record_login_failure
from tasks.security_middleware import SessionInactivityMiddleware


class SecurityMiddlewareTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.middleware = SessionInactivityMiddleware(lambda r: HttpResponse("ok"))

    def test_active_session_not_expired(self):
        from django.contrib.sessions.middleware import SessionMiddleware

        request = self.factory.get("/nodes/")
        SessionMiddleware(lambda r: None).process_request(request)
        request.session["logged_in"] = True
        request.session["last_activity"] = time.time()
        request.session["login_at"] = time.time()
        request.session.save()

        response = self.middleware(request)
        self.assertEqual(response.status_code, 200)

    def test_idle_session_expires(self):
        from django.contrib.sessions.middleware import SessionMiddleware

        request = self.factory.get("/nodes/")
        SessionMiddleware(lambda r: None).process_request(request)
        request.session["logged_in"] = True
        request.session["user_login"] = "student"
        request.session["last_activity"] = time.time() - 7200
        request.session["login_at"] = time.time() - 7200
        request.session.save()

        with patch("tasks.security_middleware.idle_timeout_seconds", return_value=3600):
            response = self.middleware(request)
        self.assertEqual(response.status_code, 302)


class LoginGuardTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    @override_settings(
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                "LOCATION": "test-login-guard",
            }
        }
    )
    def test_lockout_after_max_attempts(self):
        with patch("tasks.login_guard.max_attempts", return_value=3):
            request = self.factory.post("/")
            request.META["REMOTE_ADDR"] = "10.0.0.99"
            clear_login_attempts(request)
            for _ in range(3):
                record_login_failure(request, "bad", "user")
            locked, remaining = is_login_locked(request)
            self.assertTrue(locked)
            self.assertEqual(remaining, 0)


class LoginIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

    @override_settings(AUDIT_LOG_ENABLED=0)
    def test_successful_login_sets_session(self):
        with patch.dict(
            "os.environ",
            {
                "LAB_LOGIN": "student",
                "LAB_PASSWORD": "lab123",
                "SUPERCOMPUTER_ACCESS_KEY": "super-key-demo",
            },
            clear=False,
        ):
            response = self.client.post(
                "/",
                {
                    "role": "user",
                    "login": "student",
                    "password": "lab123",
                    "key": "super-key-demo",
                },
            )
        self.assertEqual(response.status_code, 302)
        session = self.client.session
        self.assertTrue(session.get("logged_in"))
        self.assertIn("last_activity", session)
        self.assertIn("login_at", session)

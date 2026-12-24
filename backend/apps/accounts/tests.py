"""Model and validation tests for accounts app."""

from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class AccountsModelTests(TestCase):
    def test_user_lockout_and_reset(self):
        user = User.objects.create_user(
            email="lock@test.local", username="locku", password="StrongPassword@2026!"
        )
        for _ in range(5):
            user.record_failed_login()
        self.assertTrue(user.is_locked)
        user.reset_failed_logins("127.0.0.1")
        self.assertFalse(user.is_locked)
        self.assertEqual(user.last_login_ip, "127.0.0.1")

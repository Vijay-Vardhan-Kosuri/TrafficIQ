"""RBAC inheritance and permission tests."""

from django.test import TestCase

from apps.rbac.models import Role
from apps.rbac.seed import ensure_rbac_seeded


class RbacSeedTests(TestCase):
    def test_all_six_system_roles_seeded(self):
        role_map, _ = ensure_rbac_seeded()
        self.assertEqual(len(role_map), 6)
        self.assertIn(
            "signals.approve", Role.objects.get(slug="traffic_admin").get_all_permission_codes()
        )

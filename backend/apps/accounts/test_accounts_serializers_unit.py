"""Unit tests for accounts serializers."""
from apps.accounts.serializers import ChangePasswordSerializer, LoginSerializer, UserSummarySerializer


def test_accounts_serializers_fields():
    assert "email" in UserSummarySerializer.Meta.fields
    assert "password" in LoginSerializer().fields
    assert "new_password" in ChangePasswordSerializer().fields

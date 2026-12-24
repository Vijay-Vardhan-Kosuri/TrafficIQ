"""Serializers for Authentication and User Management."""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.accounts.models import LoginHistory
from apps.rbac.permissions import (
    get_user_allowed_zone_ids,
    get_user_permissions,
)

User = get_user_model()


class UserSummarySerializer(serializers.ModelSerializer):
    """Safe user representation with roles, permissions, and zone scope."""

    full_name = serializers.ReadOnlyField()
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    allowed_zone_ids = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "full_name",
            "phone_number",
            "department",
            "badge_id",
            "is_active",
            "is_verified",
            "is_suspended",
            "is_superuser",
            "roles",
            "permissions",
            "allowed_zone_ids",
            "last_login",
            "created_at",
        ]
        read_only_fields = ["id", "is_verified", "is_superuser", "last_login", "created_at"]

    def get_roles(self, obj):
        return [
            {
                "id": str(a.role.id),
                "name": a.role.name,
                "slug": a.role.slug,
                "zone_ids": a.zone_ids,
            }
            for a in obj.role_assignments.select_related("role").all()
        ]

    def get_permissions(self, obj):
        return sorted(get_user_permissions(obj))

    def get_allowed_zone_ids(self, obj):
        zones = get_user_allowed_zone_ids(obj)
        return None if zones is None else sorted(zones)


class RegisterSerializer(serializers.ModelSerializer):
    """Public registration serializer enforcing password validation."""

    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "password",
            "confirm_password",
            "first_name",
            "last_name",
            "phone_number",
            "department",
            "badge_id",
        ]

    def validate(self, attrs):
        confirm = attrs.pop("confirm_password", None)
        if confirm is not None and attrs["password"] != confirm:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        validate_password(attrs["password"])
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        return user


class AdminUserCreateSerializer(serializers.ModelSerializer):
    """Serializer for Super Admin / Admin user creation with role assignment."""

    password = serializers.CharField(write_only=True, min_length=8)
    role_slug = serializers.CharField(write_only=True, required=False, default="traffic_operator")
    zone_ids = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False, default=list
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "password",
            "first_name",
            "last_name",
            "phone_number",
            "department",
            "badge_id",
            "is_active",
            "is_verified",
            "role_slug",
            "zone_ids",
        ]

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        role_slug = validated_data.pop("role_slug", "traffic_operator")
        zone_ids = validated_data.pop("zone_ids", [])
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        from apps.rbac.models import Role, UserRoleAssignment

        role = Role.objects.filter(slug=role_slug).first()
        if role:
            UserRoleAssignment.objects.create(user=user, role=role, zone_ids=zone_ids)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class LoginHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginHistory
        fields = [
            "id",
            "email_attempted",
            "ip_address",
            "user_agent",
            "success",
            "failure_reason",
            "created_at",
        ]

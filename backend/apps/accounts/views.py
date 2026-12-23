"""Authentication and User Management API views."""

from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import EmailVerificationToken, LoginHistory, PasswordResetToken
from apps.accounts.serializers import (
    AdminUserCreateSerializer,
    ChangePasswordSerializer,
    LoginHistorySerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserSummarySerializer,
)
from apps.audit.models import AuditLog, record_audit_event
from apps.core.middleware import get_current_request_meta
from apps.rbac.models import Role, UserRoleAssignment
from apps.rbac.permissions import HasPermission
from apps.rbac.seed import ensure_rbac_seeded

User = get_user_model()


class RegisterView(APIView):
    """Register a new TrafficIQ account (assigned City Authority / Read-Only Auditor by default)."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        ensure_rbac_seeded()
        default_role = Role.objects.filter(slug="city_auditor").first()
        if default_role:
            UserRoleAssignment.objects.get_or_create(user=user, role=default_role)

        verification = EmailVerificationToken.create_for_user(user)
        record_audit_event(
            user=user,
            action="auth.registered",
            resource_type="User",
            resource_id=user.id,
            metadata={"email": user.email},
        )
        return Response(
            {
                "message": "Registration successful. Please verify your email.",
                "user": UserSummarySerializer(user).data,
                "verification_token": verification.token,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """Authenticate user with email & password, enforce lockout/suspension, and issue JWT pair."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth_login"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower().strip()
        password = serializer.validated_data["password"]
        meta = get_current_request_meta()

        user_obj = User.objects.filter(email__iexact=email).first()
        if user_obj and user_obj.is_locked:
            LoginHistory.objects.create(
                user=user_obj,
                email_attempted=email,
                ip_address=meta.get("ip_address"),
                user_agent=meta.get("user_agent", ""),
                success=False,
                failure_reason="Account temporarily locked due to failed login attempts",
            )
            return Response(
                {"error": True, "message": "Account is temporarily locked. Try again later."},
                status=status.HTTP_403_FORBIDDEN,
            )

        user = authenticate(request, username=email, password=password)
        if user is None:
            if user_obj:
                user_obj.record_failed_login()
            LoginHistory.objects.create(
                user=user_obj,
                email_attempted=email,
                ip_address=meta.get("ip_address"),
                user_agent=meta.get("user_agent", ""),
                success=False,
                failure_reason="Invalid credentials",
            )
            record_audit_event(
                user=user_obj,
                action="auth.login_failed",
                resource_type="User",
                resource_id=user_obj.id if user_obj else "",
                status=AuditLog.STATUS_FAILURE,
                metadata={"email": email},
            )
            return Response(
                {"error": True, "message": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.is_active or user.is_suspended:
            LoginHistory.objects.create(
                user=user,
                email_attempted=email,
                ip_address=meta.get("ip_address"),
                user_agent=meta.get("user_agent", ""),
                success=False,
                failure_reason="Account inactive or suspended",
            )
            return Response(
                {"error": True, "message": "Account is inactive or suspended."},
                status=status.HTTP_403_FORBIDDEN,
            )

        user.reset_failed_logins(ip_address=meta.get("ip_address"))
        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])

        refresh = RefreshToken.for_user(user)
        LoginHistory.objects.create(
            user=user,
            email_attempted=email,
            ip_address=meta.get("ip_address"),
            user_agent=meta.get("user_agent", ""),
            success=True,
        )
        record_audit_event(
            user=user,
            action="auth.login",
            resource_type="User",
            resource_id=user.id,
        )
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSummarySerializer(user).data,
            }
        )


class LogoutView(APIView):
    """Invalidate refresh token on logout."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        record_audit_event(
            user=request.user,
            action="auth.logout",
            resource_type="User",
            resource_id=request.user.id,
        )
        return Response({"message": "Logged out successfully."})


class PasswordResetRequestView(APIView):
    """Initiate password reset workflow without leaking account existence."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        token_value = None
        if user:
            reset_token = PasswordResetToken.create_for_user(user)
            token_value = reset_token.token
            record_audit_event(
                user=user,
                action="auth.password_reset_requested",
                resource_type="User",
                resource_id=user.id,
            )
        payload = {
            "message": "If an account exists for that email, a reset token has been generated."
        }
        # Expose token only in DEBUG/testing mode so local dev & automated tests can verify flow
        from django.conf import settings

        if settings.DEBUG and token_value:
            payload["reset_token"] = token_value
        return Response(payload)


class PasswordResetConfirmView(APIView):
    """Complete password reset using a valid one-time token."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_obj = PasswordResetToken.objects.filter(
            token=serializer.validated_data["token"]
        ).first()
        if not token_obj or not token_obj.is_valid:
            return Response(
                {"error": True, "message": "Invalid or expired password reset token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = token_obj.user
        user.set_password(serializer.validated_data["new_password"])
        user.password_changed_at = timezone.now()
        user.save(update_fields=["password", "password_changed_at", "updated_at"])
        token_obj.used_at = timezone.now()
        token_obj.save(update_fields=["used_at", "updated_at"])
        record_audit_event(
            user=user,
            action="auth.password_reset_completed",
            resource_type="User",
            resource_id=user.id,
        )
        return Response({"message": "Password has been reset successfully."})


class VerifyEmailView(APIView):
    """Verify user email address using one-time verification token."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token = request.data.get("token", "")
        token_obj = EmailVerificationToken.objects.filter(token=token).first()
        if not token_obj or not token_obj.is_valid:
            return Response(
                {"error": True, "message": "Invalid or expired verification token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        token_obj.verified_at = timezone.now()
        token_obj.save(update_fields=["verified_at", "updated_at"])
        token_obj.user.is_verified = True
        token_obj.user.save(update_fields=["is_verified", "updated_at"])
        return Response({"message": "Email verified successfully."})


class ProfileView(APIView):
    """Retrieve or update authenticated user's profile."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)

    def patch(self, request):
        allowed_fields = ["first_name", "last_name", "phone_number", "department", "badge_id"]
        for field in allowed_fields:
            if field in request.data:
                setattr(request.user, field, request.data[field])
        request.user.save()
        record_audit_event(
            user=request.user,
            action="user.profile_updated",
            resource_type="User",
            resource_id=request.user.id,
        )
        return Response(UserSummarySerializer(request.user).data)


class ChangePasswordView(APIView):
    """Change password for the currently authenticated user."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data["current_password"]):
            return Response(
                {"error": True, "message": "Current password is incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.password_changed_at = timezone.now()
        request.user.save(update_fields=["password", "password_changed_at", "updated_at"])
        record_audit_event(
            user=request.user,
            action="auth.password_changed",
            resource_type="User",
            resource_id=request.user.id,
        )
        return Response({"message": "Password changed successfully."})


class LoginHistoryView(APIView):
    """Return login history for current user (or all users if Super Admin)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = LoginHistory.objects.all()
        if not request.user.is_superuser:
            qs = qs.filter(user=request.user)
        serializer = LoginHistorySerializer(qs[:50], many=True)
        return Response({"results": serializer.data})


class UserViewSet(viewsets.ModelViewSet):
    """Administrative user management with RBAC enforcement."""

    queryset = User.objects.prefetch_related("role_assignments__role").all()
    permission_classes = [HasPermission]
    permission_map = {
        "list": "users.view",
        "retrieve": "users.view",
        "create": "users.manage",
        "update": "users.manage",
        "partial_update": "users.manage",
        "destroy": "users.manage",
        "activate": "users.manage",
        "deactivate": "users.manage",
        "suspend": "users.manage",
        "assign_role": "roles.manage",
    }
    search_fields = ["email", "username", "first_name", "last_name", "department"]
    filterset_fields = ["is_active", "is_suspended", "is_verified"]

    def get_serializer_class(self):
        if self.action == "create":
            return AdminUserCreateSerializer
        return UserSummarySerializer

    def perform_create(self, serializer):
        user = serializer.save()
        record_audit_event(
            user=self.request.user,
            action="user.created",
            resource_type="User",
            resource_id=user.id,
            metadata={"email": user.email},
        )

    def perform_update(self, serializer):
        user = serializer.save()
        record_audit_event(
            user=self.request.user,
            action="user.updated",
            resource_type="User",
            resource_id=user.id,
        )

    def perform_destroy(self, instance):
        record_audit_event(
            user=self.request.user,
            action="user.deactivated",
            resource_type="User",
            resource_id=instance.id,
            metadata={"email": instance.email},
        )
        instance.is_active = False
        instance.save(update_fields=["is_active", "updated_at"])

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        user = self.get_object()
        user.is_active = True
        user.is_suspended = False
        user.locked_until = None
        user.failed_login_attempts = 0
        user.save(
            update_fields=[
                "is_active",
                "is_suspended",
                "locked_until",
                "failed_login_attempts",
                "updated_at",
            ]
        )
        record_audit_event(
            user=request.user, action="user.activated", resource_type="User", resource_id=user.id
        )
        return Response(UserSummarySerializer(user).data)

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        user.is_active = False
        user.save(update_fields=["is_active", "updated_at"])
        record_audit_event(
            user=request.user, action="user.deactivated", resource_type="User", resource_id=user.id
        )
        return Response(UserSummarySerializer(user).data)

    @action(detail=True, methods=["post"])
    def suspend(self, request, pk=None):
        user = self.get_object()
        user.is_suspended = True
        user.save(update_fields=["is_suspended", "updated_at"])
        record_audit_event(
            user=request.user, action="user.suspended", resource_type="User", resource_id=user.id
        )
        return Response(UserSummarySerializer(user).data)

    @action(detail=True, methods=["post"], url_path="assign-role")
    def assign_role(self, request, pk=None):
        user = self.get_object()
        role_slug = request.data.get("role_slug")
        zone_ids = request.data.get("zone_ids", [])
        role = Role.objects.filter(slug=role_slug).first()
        if not role:
            return Response(
                {"error": True, "message": "Role not found."}, status=status.HTTP_404_NOT_FOUND
            )
        UserRoleAssignment.objects.filter(user=user).delete()
        UserRoleAssignment.objects.create(
            user=user, role=role, assigned_by=request.user, zone_ids=zone_ids
        )
        record_audit_event(
            user=request.user,
            action="user.role_assigned",
            resource_type="User",
            resource_id=user.id,
            metadata={"role_slug": role_slug, "zone_ids": zone_ids},
        )
        return Response(UserSummarySerializer(user).data)

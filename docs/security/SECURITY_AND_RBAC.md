# TrafficIQ Security & RBAC Guide

## Authentication
- JWT Access & Refresh tokens (`djangorestframework-simplejwt`) with refresh rotation and token blacklisting on logout.
- Failed login tracking with automatic 15-minute lockout after 5 consecutive failures.
- Single-use `PasswordResetToken` and `EmailVerificationToken` with expiration.

## Role-Based Access Control (RBAC)
- Backend-enforced permissions via `apps.rbac.permissions.HasPermission` and `UserRoleAssignment`.
- Hierarchical permission inheritance: `city_auditor` → `traffic_operator` → `traffic_admin` → `super_admin`.
- Zone-level data isolation via `get_user_allowed_zone_ids(user)` across cameras, density, congestion, predictions, incidents, signals, maintenance, and notifications.
- Camera RTSP credentials are write-only and masked in all API responses (`masked_stream_url`).
- `AuditLog` records are immutable at both the ORM and API layers.

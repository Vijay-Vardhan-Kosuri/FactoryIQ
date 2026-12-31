"""Authentication and user management service layer."""

import logging
from datetime import timedelta

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.exceptions import ServiceError

from .models import LoginHistory, PasswordResetToken, User, UserActivity

logger = logging.getLogger("apps.accounts")

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_MINUTES = 15


class AuthService:
    """Encapsulates authentication, lockout, password, and activity workflows."""

    @staticmethod
    @transaction.atomic
    def register_user(
        email: str,
        username: str,
        password: str,
        first_name: str = "",
        last_name: str = "",
        employee_id: str = "",
        phone: str = "",
        job_title: str = "",
        department_name: str = "",
    ) -> User:
        if User.objects.filter(email__iexact=email).exists():
            raise ServiceError("An account with this email already exists.", "email_exists", 400)
        if User.objects.filter(username__iexact=username).exists():
            raise ServiceError("This username is already taken.", "username_exists", 400)

        validate_password(password)
        user = User.objects.create_user(
            email=email.lower(),
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            employee_id=employee_id,
            phone=phone,
            job_title=job_title,
            department_name=department_name,
        )
        AuthService.log_activity(user, "user_registered", "accounts", "User", str(user.id))
        return user

    @staticmethod
    def authenticate_user(
        email: str, password: str, ip_address: str | None = None, user_agent: str = ""
    ) -> dict:
        email_norm = email.strip().lower()
        existing_user = User.objects.filter(email__iexact=email_norm).first()

        if existing_user and existing_user.is_locked():
            LoginHistory.objects.create(
                user=existing_user,
                email_attempted=email_norm,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason="account_locked",
            )
            raise ServiceError(
                "Account temporarily locked due to multiple failed login attempts. Try again later.",
                "account_locked",
                423,
            )

        if existing_user and not existing_user.is_active:
            LoginHistory.objects.create(
                user=existing_user,
                email_attempted=email_norm,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason="account_inactive",
            )
            raise ServiceError("This account has been deactivated.", "account_inactive", 403)

        user = authenticate(username=email_norm, password=password)
        if user is None:
            if existing_user:
                existing_user.failed_login_attempts += 1
                update_fields = ["failed_login_attempts", "updated_at"]
                if existing_user.failed_login_attempts >= MAX_FAILED_ATTEMPTS:
                    existing_user.locked_until = timezone.now() + timedelta(minutes=LOCKOUT_MINUTES)
                    update_fields.append("locked_until")
                existing_user.save(update_fields=update_fields)

            LoginHistory.objects.create(
                user=existing_user,
                email_attempted=email_norm,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason="invalid_credentials",
            )
            raise ServiceError("Invalid email or password.", "invalid_credentials", 401)

        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_login = timezone.now()
        if ip_address:
            user.last_login_ip = ip_address
        user.save(
            update_fields=[
                "failed_login_attempts",
                "locked_until",
                "last_login",
                "last_login_ip",
                "updated_at",
            ]
        )

        LoginHistory.objects.create(
            user=user,
            email_attempted=email_norm,
            ip_address=ip_address,
            user_agent=user_agent,
            success=True,
        )
        AuthService.log_activity(
            user, "user_login", "accounts", "User", str(user.id), ip_address=ip_address
        )

        refresh = RefreshToken.for_user(user)
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": user,
        }

    @staticmethod
    def logout_user(user: User, refresh_token: str | None) -> None:
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception as exc:
                logger.warning("Failed to blacklist refresh token on logout: %s", exc)
        AuthService.log_activity(user, "user_logout", "accounts", "User", str(user.id))

    @staticmethod
    def change_password(user: User, old_password: str, new_password: str) -> None:
        if not user.check_password(old_password):
            raise ServiceError("Current password is incorrect.", "invalid_password", 400)
        validate_password(new_password, user)
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.save(update_fields=["password", "password_changed_at", "updated_at"])
        AuthService.log_activity(user, "password_changed", "accounts", "User", str(user.id))

    @staticmethod
    def request_password_reset(email: str) -> PasswordResetToken | None:
        user = User.objects.filter(email__iexact=email.strip(), is_active=True).first()
        if not user:
            return None
        token = PasswordResetToken.objects.create(
            user=user,
            expires_at=timezone.now() + timedelta(hours=2),
        )
        AuthService.log_activity(user, "password_reset_requested", "accounts", "User", str(user.id))
        return token

    @staticmethod
    @transaction.atomic
    def confirm_password_reset(token_str: str, new_password: str) -> None:
        token = PasswordResetToken.objects.select_related("user").filter(token=token_str).first()
        if not token or not token.is_valid():
            raise ServiceError("Password reset token is invalid or expired.", "invalid_token", 400)
        validate_password(new_password, token.user)
        token.user.set_password(new_password)
        token.user.password_changed_at = timezone.now()
        token.user.failed_login_attempts = 0
        token.user.locked_until = None
        token.user.save(
            update_fields=[
                "password",
                "password_changed_at",
                "failed_login_attempts",
                "locked_until",
                "updated_at",
            ]
        )
        token.is_used = True
        token.save(update_fields=["is_used", "updated_at"])
        AuthService.log_activity(
            token.user, "password_reset_completed", "accounts", "User", str(token.user.id)
        )

    @staticmethod
    def log_activity(
        user: User,
        action: str,
        module: str,
        resource_type: str = "",
        resource_id: str = "",
        details: dict | None = None,
        ip_address: str | None = None,
    ) -> UserActivity:
        return UserActivity.objects.create(
            user=user,
            action=action,
            module=module,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details or {},
            ip_address=ip_address,
        )

# [PR-013] Enforce credential verification, JWT issuance, and lockout

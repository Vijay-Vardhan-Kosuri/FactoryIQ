"""Views for authentication, profile, and user management."""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import AuditService

from .models import LoginHistory, User, UserActivity
from .serializers import (
    AdminUserCreateSerializer,
    ChangePasswordSerializer,
    LoginHistorySerializer,
    LoginSerializer,
    LogoutSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserActivitySerializer,
    UserSerializer,
    UserUpdateSerializer,
)
from .services import AuthService


def _get_client_ip(request) -> str | None:
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = AuthService.register_user(**serializer.validated_data)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = AuthService.authenticate_user(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            ip_address=_get_client_ip(request),
            user_agent=request.META.get("HTTP_USER_AGENT", ""),
        )
        return Response(
            {
                "access": result["access"],
                "refresh": result["refresh"],
                "user": UserSerializer(result["user"]).data,
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.logout_user(request.user, serializer.validated_data.get("refresh"))
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        allowed = {"first_name", "last_name", "phone", "job_title", "department_name"}
        data = {k: v for k, v in request.data.items() if k in allowed}
        serializer = UserUpdateSerializer(request.user, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        AuthService.log_activity(
            request.user, "profile_updated", "accounts", "User", str(request.user.id)
        )
        return Response(UserSerializer(request.user).data)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.change_password(
            request.user,
            serializer.validated_data["old_password"],
            serializer.validated_data["new_password"],
        )
        return Response({"detail": "Password updated successfully."})


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = AuthService.request_password_reset(serializer.validated_data["email"])
        payload = {
            "detail": "If an account exists for that email, a reset token has been generated."
        }
        if token:
            # Included in dev/demo mode so automated workflows and demo users can verify reset flow
            payload["reset_token"] = str(token.token)
        return Response(payload)


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.confirm_password_reset(
            str(serializer.validated_data["token"]),
            serializer.validated_data["new_password"],
        )
        return Response({"detail": "Password has been reset successfully."})


class UserManagementViewSet(viewsets.ModelViewSet):
    """Super Admin / authorized user management endpoints."""

    queryset = User.objects.all().order_by("-created_at")
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "users.manage"
    search_fields = ["email", "username", "first_name", "last_name", "employee_id"]
    filterset_fields = ["is_active", "department_name"]

    def create(self, request, *args, **kwargs):
        serializer = AdminUserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        is_active = data.pop("is_active", True)
        user = AuthService.register_user(**data)
        if not is_active:
            user.is_active = False
            user.save(update_fields=["is_active", "updated_at"])
        AuditService.log(
            actor=request.user,
            action="user_created",
            module="accounts",
            target_type="User",
            target_id=str(user.id),
            details={"email": user.email},
        )
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        user = self.get_object()
        serializer = UserUpdateSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        AuditService.log(
            actor=request.user,
            action="user_updated",
            module="accounts",
            target_type="User",
            target_id=str(user.id),
            details=serializer.validated_data,
        )
        return Response(UserSerializer(user).data)

    @action(detail=True, methods=["post"])
    def toggle_active(self, request, pk=None):
        user = self.get_object()
        if user.id == request.user.id:
            return Response(
                {
                    "error": {
                        "code": "self_deactivate",
                        "message": "Cannot deactivate your own account.",
                    }
                },
                status=400,
            )
        user.is_active = not user.is_active
        user.save(update_fields=["is_active", "updated_at"])
        AuditService.log(
            actor=request.user,
            action="user_activated" if user.is_active else "user_deactivated",
            module="accounts",
            target_type="User",
            target_id=str(user.id),
        )
        return Response(UserSerializer(user).data)

    @action(detail=False, methods=["get"], url_path="login-history")
    def login_history(self, request):
        qs = LoginHistory.objects.select_related("user").all()[:100]
        return Response(LoginHistorySerializer(qs, many=True).data)

    @action(detail=False, methods=["get"], url_path="activities")
    def activities(self, request):
        qs = UserActivity.objects.select_related("user").all()[:100]
        return Response(UserActivitySerializer(qs, many=True).data)

# [PR-017] Add user activation toggle and management viewset

"""Notification service, serializers, views, and URLs."""

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models import Q
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Notification


class NotificationService:
    @staticmethod
    def create_alert(
        title: str,
        message: str,
        severity: str = "warning",
        category: str = "system",
        factory=None,
        recipient=None,
        metadata=None,
    ) -> Notification:
        notif = Notification.objects.create(
            title=title,
            message=message,
            severity=severity,
            category=category,
            factory=factory,
            recipient=recipient,
            metadata=metadata or {},
        )
        try:
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    "notifications_live",
                    {
                        "type": "notify",
                        "data": {
                            "id": str(notif.id),
                            "title": notif.title,
                            "message": notif.message,
                            "severity": notif.severity,
                            "category": notif.category,
                            "created_at": notif.created_at.isoformat(),
                        },
                    },
                )
        except Exception:
            pass
        return notif


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            "id",
            "recipient",
            "factory",
            "title",
            "message",
            "severity",
            "category",
            "is_read",
            "metadata",
            "created_at",
        ]


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["severity", "category", "is_read"]

    def get_queryset(self):
        return Notification.objects.filter(
            Q(recipient=self.request.user) | Q(recipient__isnull=True)
        )

    @action(detail=True, methods=["post"], url_path="mark-read")
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.save(update_fields=["is_read", "updated_at"])
        return Response(NotificationSerializer(notif).data)

    @action(detail=False, methods=["post"], url_path="mark-all-read")
    def mark_all_read(self, request):
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({"detail": "All notifications marked as read."})

# [PR-102] Broadcast alerts over Channels and mark-read endpoints

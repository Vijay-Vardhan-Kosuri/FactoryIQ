"""Views for factories, departments, production lines, shifts, and operators."""

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.authorization.permissions import (
    FactoryScopeMixin,
    HasRBACPermission,
    get_accessible_factory_ids,
)
from apps.authorization.services import AuditService

from .models import Department, Factory, Operator, ProductionLine, Shift
from .serializers import (
    DepartmentSerializer,
    FactorySerializer,
    OperatorSerializer,
    ProductionLineSerializer,
    ShiftSerializer,
)


class FactoryViewSet(viewsets.ModelViewSet):
    queryset = Factory.objects.select_related("manager").all()
    serializer_class = FactorySerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "factories.view",
        "retrieve": "factories.view",
        "create": "factories.manage",
        "update": "factories.manage",
        "partial_update": "factories.manage",
        "destroy": "factories.manage",
    }
    search_fields = ["code", "name", "location", "country"]
    filterset_fields = ["is_active", "country"]

    def get_queryset(self):
        qs = super().get_queryset()
        factory_ids = get_accessible_factory_ids(self.request.user)
        if factory_ids is None:
            return qs
        return qs.filter(id__in=factory_ids)

    def perform_create(self, serializer):
        obj = serializer.save()
        AuditService.log(
            self.request.user,
            "factory_created",
            "factories",
            "Factory",
            str(obj.id),
            {"code": obj.code},
        )

    def perform_destroy(self, instance):
        instance.soft_delete()
        AuditService.log(
            self.request.user, "factory_deleted", "factories", "Factory", str(instance.id)
        )


class DepartmentViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = Department.objects.select_related("factory", "head").all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "factories.view",
        "retrieve": "factories.view",
        "create": "factories.manage",
        "update": "factories.manage",
        "partial_update": "factories.manage",
        "destroy": "factories.manage",
    }
    filterset_fields = ["factory"]
    search_fields = ["code", "name"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())


class ProductionLineViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = ProductionLine.objects.select_related("factory", "department", "supervisor").all()
    serializer_class = ProductionLineSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "factories.view",
        "retrieve": "factories.view",
        "create": "factories.manage",
        "update": "factories.manage",
        "partial_update": "factories.manage",
        "destroy": "factories.manage",
    }
    filterset_fields = ["factory", "department", "status"]
    search_fields = ["code", "name"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())


class ShiftViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = Shift.objects.select_related("factory").all()
    serializer_class = ShiftSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "factories.view",
        "retrieve": "factories.view",
        "create": "factories.manage",
        "update": "factories.manage",
        "partial_update": "factories.manage",
        "destroy": "factories.manage",
    }
    filterset_fields = ["factory", "is_active"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())


class OperatorViewSet(FactoryScopeMixin, viewsets.ModelViewSet):
    queryset = Operator.objects.select_related(
        "factory", "department", "assigned_line", "shift"
    ).all()
    serializer_class = OperatorSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "factories.view",
        "retrieve": "factories.view",
        "create": "factories.manage",
        "update": "factories.manage",
        "partial_update": "factories.manage",
        "destroy": "factories.manage",
    }
    filterset_fields = ["factory", "assigned_line", "shift", "skill_level", "is_active"]
    search_fields = ["employee_code", "full_name"]

    def get_queryset(self):
        return self.filter_by_factory_scope(super().get_queryset())

# [PR-031] Expose factory, department, line, shift, and operator APIs

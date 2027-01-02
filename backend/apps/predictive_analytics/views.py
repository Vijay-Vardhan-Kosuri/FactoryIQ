"""Serializers, views, and URLs for predictive maintenance."""

from rest_framework import serializers, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authorization.permissions import HasRBACPermission, get_accessible_factory_ids
from apps.machines.models import Machine

from .ml_pipeline import PredictiveMaintenanceService
from .models import MLModelVersion, PredictiveMaintenanceResult


class MLModelVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModelVersion
        fields = [
            "id",
            "name",
            "version",
            "algorithm",
            "task_type",
            "accuracy",
            "precision",
            "recall",
            "f1_score",
            "roc_auc",
            "rmse",
            "training_samples",
            "feature_columns",
            "is_active",
            "notes",
            "created_at",
        ]


class PredictiveMaintenanceResultSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    machine_name = serializers.CharField(source="machine.name", read_only=True)
    factory_name = serializers.CharField(source="machine.factory.name", read_only=True)
    model_version_label = serializers.CharField(
        source="model_version.version", read_only=True, default="N/A"
    )

    class Meta:
        model = PredictiveMaintenanceResult
        fields = [
            "id",
            "machine",
            "machine_code",
            "machine_name",
            "factory_name",
            "model_version",
            "model_version_label",
            "health_score",
            "failure_probability",
            "risk_level",
            "estimated_rul_hours",
            "confidence_score",
            "recommended_priority",
            "recommendation_text",
            "supporting_indicators",
            "is_simulated_data",
            "disclaimer",
            "predicted_at",
        ]


class MLModelVersionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MLModelVersion.objects.all()
    serializer_class = MLModelVersionSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "predictive.view"


class PredictiveResultViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PredictiveMaintenanceResult.objects.select_related(
        "machine", "machine__factory", "model_version"
    ).all()
    serializer_class = PredictiveMaintenanceResultSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "predictive.view"
    filterset_fields = ["machine", "risk_level", "recommended_priority"]

    def get_queryset(self):
        qs = super().get_queryset()
        factory_ids = get_accessible_factory_ids(self.request.user)
        if factory_ids is None:
            return qs
        return qs.filter(machine__factory_id__in=factory_ids)


class TrainModelView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "predictive.train"

    def post(self, request):
        algorithm = request.data.get("algorithm", "xgboost")
        model_ver = PredictiveMaintenanceService.train_models(
            algorithm=algorithm, trained_by=request.user
        )
        return Response(MLModelVersionSerializer(model_ver).data, status=status.HTTP_201_CREATED)


class PredictMachineView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "predictive.view"

    def post(self, request):
        machine_id = request.data.get("machine_id")
        if machine_id:
            machine = Machine.objects.select_related("factory").get(pk=machine_id)
            result = PredictiveMaintenanceService.predict_machine(machine)
            return Response(
                PredictiveMaintenanceResultSerializer(result).data, status=status.HTTP_201_CREATED
            )

        # Predict for all accessible machines
        qs = Machine.objects.select_related("factory").all()
        factory_ids = get_accessible_factory_ids(request.user)
        if factory_ids is not None:
            qs = qs.filter(factory_id__in=factory_ids)
        results = [PredictiveMaintenanceService.predict_machine(m) for m in qs[:30]]
        return Response(
            PredictiveMaintenanceResultSerializer(results, many=True).data,
            status=status.HTTP_201_CREATED,
        )

# [PR-065] Expose model training, scoring, and history endpoints

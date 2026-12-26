from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from db_connection.bounds import column_bounds
from db_connection.models import flocculation_data
from floc_analyzer.serializers import (
    OptimizeFlocculationSerializer,
    PredictECSerializer,
    PredictPHSerializer,
    PredictTurSerializer,
)
from prediction.model_store import load_model
from prediction.optimization import minimize

SLIDER_COLUMNS = [
    "initial_pH",
    "initial_EC",
    "initial_turbidity",
    "floc_dose",
    "floc_concentration",
    "floc_saline_Molarity",
    "floc_cactus_share",
    "floc_vol",
    "saline_concentration",
    "stirring_speed_coagulation_phase",
    "duration_coagulation_phase",
    "stirring_speed_flocculation_phase",
    "duration_flocculation_phase",
    "duration_sedimentation_phase",
]


def choices(column: str) -> list[list[str]]:
    """All different values of a column as [value, label], in order of appearance."""
    values = flocculation_data.objects.order_by("id").values_list(column, flat=True)
    return [[value, value] for value in dict.fromkeys(values)]


class SurfaceWaterListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(choices("surface_water"))


class FlocculantListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(choices("flocculant"))


class FlocculationBoundsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(column_bounds(flocculation_data, SLIDER_COLUMNS))


class PredictECView(GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = PredictECSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        floc_vol = data["floc_dose"] / data["floc_concentration"]
        inputs = [*data.values(), floc_vol, floc_vol * data["floc_saline_Molarity"]]
        return Response(
            {
                **data,
                "floc_vol": inputs[4],
                "saline concentration": inputs[5],
                "final_EC": load_model("ec").predict_one(inputs),
            }
        )


class PredictPHView(GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = PredictPHSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        model = load_model("ph")
        return Response({**data, "final_pH": model.predict_one([data[name] for name in model.features])})


class PredictTurView(GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = PredictTurSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        model = load_model("tur")
        return Response(
            {
                "flocculant": None,
                **data,
                "final_turbidity": model.predict_one([data[name] for name in model.features]),
            }
        )


class OptimizeFlocculationView(GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = OptimizeFlocculationSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        pred_type = serializer.validated_data["pred_type"]
        bounds = serializer.bounds()
        if pred_type == "ec":
            bounds |= self.solution_bounds(bounds)

        lowest, inputs = minimize(load_model(pred_type), bounds)
        if pred_type == "ec":
            inputs["saline concentration"] = inputs.pop("saline_concentration")
        output_name = {"ec": "final_EC", "ph": "final_pH", "tur": "final_turbidity"}[pred_type]
        return Response(
            {"flocculant": serializer.validated_data.get("flocculant"), **inputs, output_name: lowest}
        )

    @staticmethod
    def solution_bounds(bounds) -> dict[str, tuple[float, float]]:
        """Bounds of the two values that follow from dose, concentration and molarity."""
        volumes = sorted(
            dose / concentration
            for dose, concentration in zip(bounds["floc_dose"], bounds["floc_concentration"], strict=True)
        )
        salines = sorted(
            dose / concentration * molarity
            for dose, concentration, molarity in zip(
                bounds["floc_dose"], bounds["floc_concentration"], bounds["floc_saline_Molarity"], strict=True
            )
        )
        return {"floc_vol": tuple(volumes), "saline_concentration": tuple(salines)}

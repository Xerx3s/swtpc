from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from bsf_concept.serializers import OptimizeBsfSerializer, PredictBsfSerializer
from db_connection.bounds import column_bounds
from db_connection.models import bsf_data
from prediction.model_store import load_model
from prediction.optimization import minimize


class BsfBoundsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(column_bounds(bsf_data, load_model("bsf").features))


class PredictBsfView(GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = PredictBsfSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        model = load_model("bsf")
        return Response(
            {**data, "final_turbidity": model.predict_one([data[name] for name in model.features])}
        )


class OptimizeBsfView(GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = OptimizeBsfSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lowest, inputs = minimize(load_model("bsf"), serializer.bounds())
        return Response({**inputs, "final_turbidity": lowest})

from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from aaa_doser.dosing import OutsideResearchData, coverage
from aaa_doser.serializers import PredictAAASerializer


class PredictAAAView(GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = PredictAAASerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        competing = {
            "Cl": data["concentration_chloride"],
            "SO4": data["concentration_sulfate"],
            "HCO3": data["concentration_bicarbonate"],
            "HPO4": data["concentration_hydrogen_phosphate"],
            "As": data["concentration_arsenic"],
        }
        try:
            result = coverage(data["contact_time"], data["concentration"], competing)
        except OutsideResearchData:
            result = "ERROR"
        return Response(
            {
                "concentration": data["concentration"],
                "time": data["contact_time"],
                **{f"c{ion}": value for ion, value in competing.items()},
                "coverage": result,
            }
        )

from rest_framework.exceptions import APIException
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from sodis_forecast.forecast import forecast
from sodis_forecast.radiation import WeatherUnavailable, sun_hours
from sodis_forecast.serializers import PositionSerializer, SodisForecastSerializer


class WeatherServiceError(APIException):
    status_code = 503
    default_detail = "The weather forecast is currently not available."


class SodisForecastView(GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = SodisForecastSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            result, message, duration = forecast(**data)
        except WeatherUnavailable as error:
            raise WeatherServiceError from error
        return Response({**data, "message": message, "duration": duration, "result": result})


class SunHoursView(APIView):
    """First and last useful hour for SODIS today, in local time."""

    permission_classes = [AllowAny]

    def get(self, request):
        serializer = PositionSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        rise, sunset = sun_hours(**serializer.validated_data)
        return Response({"rise": rise, "set": sunset})

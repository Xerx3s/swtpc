from rest_framework import serializers

from prediction.fields import WholeNumberField


class PositionSerializer(serializers.Serializer):
    latitude = serializers.FloatField(initial=0, min_value=-90, max_value=90)
    longitude = serializers.FloatField(initial=0, min_value=-180, max_value=180)


class SodisForecastSerializer(PositionSerializer):
    starting_hour = WholeNumberField(initial=8, min_value=0, max_value=23)
    water_temperature = WholeNumberField(initial=18, min_value=0, max_value=100)
    target_logdis = WholeNumberField(initial=4, min_value=1, max_value=10)

from rest_framework import serializers


class PredictAAASerializer(serializers.Serializer):
    concentration = serializers.FloatField(initial=5, min_value=0)
    contact_time = serializers.FloatField(initial=10, min_value=0)
    concentration_chloride = serializers.FloatField(initial=0, min_value=0)
    concentration_sulfate = serializers.FloatField(initial=0, min_value=0)
    concentration_bicarbonate = serializers.FloatField(initial=0, min_value=0)
    concentration_hydrogen_phosphate = serializers.FloatField(initial=0, min_value=0)
    concentration_arsenic = serializers.FloatField(initial=0, min_value=0)

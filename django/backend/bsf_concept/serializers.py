from rest_framework import serializers

from prediction.fields import RangeSerializer, WholeNumberField


class PredictBsfSerializer(serializers.Serializer):
    diameter = WholeNumberField(initial=30, min_value=0)
    material_height = serializers.FloatField(initial=10, min_value=0)
    mean_grain_diameter = serializers.FloatField(initial=0.3, min_value=0)
    mean_flow = serializers.FloatField(initial=10, min_value=0)
    mean_pause = WholeNumberField(initial=24, min_value=0)
    time_schmutzdecke = WholeNumberField(initial=14, min_value=0)
    initial_turbidity = WholeNumberField(initial=50, min_value=0)


class OptimizeBsfSerializer(RangeSerializer):
    diameter_min = WholeNumberField(initial=30, min_value=0)
    diameter_max = WholeNumberField(initial=30, min_value=0)
    material_height_min = serializers.FloatField(initial=10, min_value=0)
    material_height_max = serializers.FloatField(initial=10, min_value=0)
    mean_grain_diameter_min = serializers.FloatField(initial=0.3, min_value=0)
    mean_grain_diameter_max = serializers.FloatField(initial=0.3, min_value=0)
    mean_flow_min = serializers.FloatField(initial=10, min_value=0)
    mean_flow_max = serializers.FloatField(initial=10, min_value=0)
    mean_pause_min = WholeNumberField(initial=24, min_value=0)
    mean_pause_max = WholeNumberField(initial=24, min_value=0)
    time_schmutzdecke_min = WholeNumberField(initial=14, min_value=0)
    time_schmutzdecke_max = WholeNumberField(initial=14, min_value=0)
    initial_turbidity_min = WholeNumberField(initial=50, min_value=0)
    initial_turbidity_max = WholeNumberField(initial=50, min_value=0)

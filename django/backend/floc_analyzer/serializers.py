from rest_framework import serializers

from prediction.fields import RangeSerializer, WholeNumberField


class PredictECSerializer(serializers.Serializer):
    initial_EC = WholeNumberField(initial=400, min_value=0)
    floc_concentration = serializers.FloatField(initial=20)
    floc_saline_Molarity = serializers.FloatField(initial=0.3, min_value=0)
    floc_dose = WholeNumberField(initial=200, min_value=0)

    def validate_floc_concentration(self, value):
        if value <= 0:
            raise serializers.ValidationError("Must be larger than 0.")
        return value


class PredictPHSerializer(serializers.Serializer):
    initial_pH = serializers.FloatField(initial=8.5, min_value=0, max_value=14)
    floc_concentration = serializers.FloatField(initial=20, min_value=0)
    floc_saline_Molarity = serializers.FloatField(initial=0.3, min_value=0)
    floc_dose = WholeNumberField(initial=200, min_value=0)


class PredictTurSerializer(serializers.Serializer):
    flocculant = serializers.CharField(initial="Moringa", max_length=50, required=False, allow_null=True)
    initial_pH = serializers.FloatField(initial=8.5, min_value=0, max_value=14)
    initial_EC = WholeNumberField(initial=400, min_value=0)
    initial_turbidity = WholeNumberField(initial=135, min_value=0)
    floc_saline_Molarity = serializers.FloatField(initial=0.3, min_value=0)
    floc_dose = WholeNumberField(initial=200, min_value=0)
    floc_cactus_share = WholeNumberField(initial=0, min_value=0, max_value=100)
    stirring_speed_coagulation_phase = WholeNumberField(initial=100, min_value=0)
    duration_coagulation_phase = WholeNumberField(initial=1, min_value=0)
    stirring_speed_flocculation_phase = WholeNumberField(initial=20, min_value=0)
    duration_flocculation_phase = WholeNumberField(initial=15, min_value=0)
    duration_sedimentation_phase = WholeNumberField(initial=45, min_value=0)


class OptimizeFlocculationSerializer(RangeSerializer):
    pred_type = serializers.ChoiceField(choices=["ec", "ph", "tur"], initial="tur")
    flocculant = serializers.CharField(initial="Moringa", max_length=50, required=False, allow_null=True)
    initial_pH_min = serializers.FloatField(initial=8.5, min_value=0, max_value=14)
    initial_pH_max = serializers.FloatField(initial=8.5, min_value=0, max_value=14)
    initial_EC_min = WholeNumberField(initial=400, min_value=0)
    initial_EC_max = WholeNumberField(initial=400, min_value=0)
    initial_turbidity_min = WholeNumberField(initial=135, min_value=0)
    initial_turbidity_max = WholeNumberField(initial=135, min_value=0)
    floc_concentration_min = WholeNumberField(initial=20, min_value=1)
    floc_concentration_max = WholeNumberField(initial=20, min_value=1)
    floc_saline_Molarity_min = serializers.FloatField(initial=0.3, min_value=0)
    floc_saline_Molarity_max = serializers.FloatField(initial=0.3, min_value=0)
    floc_dose_min = WholeNumberField(initial=200, min_value=0)
    floc_dose_max = WholeNumberField(initial=200, min_value=0)
    floc_cactus_share_min = WholeNumberField(initial=0, min_value=0, max_value=100)
    floc_cactus_share_max = WholeNumberField(initial=0, min_value=0, max_value=100)
    stirring_speed_coagulation_phase_min = WholeNumberField(initial=100, min_value=0)
    stirring_speed_coagulation_phase_max = WholeNumberField(initial=100, min_value=0)
    duration_coagulation_phase_min = WholeNumberField(initial=1, min_value=0)
    duration_coagulation_phase_max = WholeNumberField(initial=1, min_value=0)
    stirring_speed_flocculation_phase_min = WholeNumberField(initial=20, min_value=0)
    stirring_speed_flocculation_phase_max = WholeNumberField(initial=20, min_value=0)
    duration_flocculation_phase_min = WholeNumberField(initial=15, min_value=0)
    duration_flocculation_phase_max = WholeNumberField(initial=15, min_value=0)
    duration_sedimentation_phase_min = WholeNumberField(initial=45, min_value=0)
    duration_sedimentation_phase_max = WholeNumberField(initial=45, min_value=0)

from rest_framework import serializers


class WholeNumberField(serializers.FloatField):
    """Accepts 12 as well as 12.5 and cuts off the decimals.

    The sliders of the web interface also send decimals for whole numbers.
    """

    def to_internal_value(self, data):
        return int(super().to_internal_value(data))


class RangeSerializer(serializers.Serializer):
    """Reads pairs of ``<name>_min`` and ``<name>_max``."""

    def validate(self, attrs):
        for name in attrs:
            if name.endswith("_min") and attrs[name] > attrs[name[:-4] + "_max"]:
                raise serializers.ValidationError({name: "The minimum is larger than the maximum."})
        return attrs

    def bounds(self) -> dict[str, tuple[float, float]]:
        data = self.validated_data
        return {name[:-4]: (data[name], data[name[:-4] + "_max"]) for name in data if name.endswith("_min")}

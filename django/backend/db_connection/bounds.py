from django.db.models import Max, Min

# Added to the largest known value so that it can be selected on the sliders.
MARGIN = 0.1


def column_bounds(model, columns) -> dict[str, list[float]]:
    """Smallest and largest value of each column in the research data."""
    aggregates = {}
    for column in columns:
        aggregates[f"{column}_low"] = Min(column)
        aggregates[f"{column}_high"] = Max(column)
    values = model.objects.aggregate(**aggregates)
    return {
        column: [values[f"{column}_low"], values[f"{column}_high"] + MARGIN]
        for column in columns
        if values[f"{column}_low"] is not None
    }

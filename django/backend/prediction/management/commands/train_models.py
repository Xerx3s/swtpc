from django.core.management.base import BaseCommand

from prediction.specs import SPECS
from prediction.training import train


class Command(BaseCommand):
    help = "Train the prediction models from the database and show how good they are."

    def add_arguments(self, parser):
        parser.add_argument(
            "names", nargs="*", metavar="model", help=f"one of {', '.join(SPECS)}; default: all"
        )
        parser.add_argument("--save", action="store_true", help="replace the stored models with the new ones")

    def handle(self, *args, names, save, **options):
        if unknown := set(names) - set(SPECS):
            self.stderr.write(f"Unknown model: {', '.join(sorted(unknown))}")
            raise SystemExit(1)
        for name in names or SPECS:
            model, result = train(name)
            self.stdout.write(
                f"{name}: R² train {result.train_score:.4f}, R² test {result.test_score:.4f}, "
                f"RMSE {result.rmse:.2f}, MAE {result.mae:.2f} ({result.rows} test rows)"
            )
            if SPECS[name].copies > 1:
                self.stdout.write(
                    self.style.WARNING("  Rows are used several times, so the test score is too optimistic.")
                )
            if save:
                self.stdout.write(f"  saved to {model.save(name)}; restart the server to use it")

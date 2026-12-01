"""Import pure modules without executing HA integration setup."""
import importlib
from pathlib import Path
import sys
import types
NAME = "raiffeisen_unit"
if NAME not in sys.modules:
    package = types.ModuleType(NAME)
    package.__path__ = [str(Path(__file__).resolve().parents[1] / "custom_components/raiffeisen_mortgage_rates")]
    sys.modules[NAME] = package
models = importlib.import_module(NAME + ".models")
api = importlib.import_module(NAME + ".api")

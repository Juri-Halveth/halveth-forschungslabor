"""The bounded benchmark and CDCL reference have different global budgets."""

import importlib.util
from pathlib import Path


def load():
    path = Path(__file__).with_name("HALVETH-REISSVERSCHLUSS-FAKTOREN.py")
    spec = importlib.util.spec_from_file_location("halveth_factors", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

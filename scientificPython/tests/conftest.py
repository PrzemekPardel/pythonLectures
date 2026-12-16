import importlib.util
import sys
from pathlib import Path

import pytest

COURSE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(COURSE_DIR))


@pytest.fixture(scope="session")
def workflow():
    """Moduł 14 (nazwa pliku zaczyna się od cyfry, stąd import przez importlib)."""
    spec = importlib.util.spec_from_file_location(
        "workflow", COURSE_DIR / "14_reproducible_workflow.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

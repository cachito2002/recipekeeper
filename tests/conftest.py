import shutil
from pathlib import Path

import pytest

from recipekeeper import create_app

SEED_RECIPES = Path(__file__).resolve().parent.parent / "recipes"


@pytest.fixture
def recipes_dir(tmp_path):
    """A temporary copy of the seed recipes so tests never touch the real files."""
    target = tmp_path / "recipes"
    shutil.copytree(SEED_RECIPES, target)
    return target


@pytest.fixture
def app(recipes_dir):
    return create_app({"TESTING": True, "RECIPES_DIR": str(recipes_dir)})


@pytest.fixture
def client(app):
    return app.test_client()

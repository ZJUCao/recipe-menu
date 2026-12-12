"""The settings of a data folder.

They are the language, the meals, the servings, the dishes of each meal, the editor, and the
recent weeks.
"""

from recipe_menu.settings._meal import Meal
from recipe_menu.settings._read import read_settings
from recipe_menu.settings._settings import Settings

__all__ = ["Meal", "Settings", "read_settings"]

"""
Copyright (c) Cutleast
"""

import importlib
import pkgutil
from types import ModuleType

import demos
from demos.demo import Demo


def load_demos() -> list[type[Demo]]:
    """
    Imports all modules of the `demos` package.

    Returns:
        list[type[Demo]]: The demos they contain, sorted by their title.
    """

    result: list[type[Demo]] = []
    for module_info in pkgutil.iter_modules(demos.__path__, f"{demos.__name__}."):
        module: ModuleType = importlib.import_module(module_info.name)
        result.extend(
            member
            for member in vars(module).values()
            if isinstance(member, type)
            and issubclass(member, Demo)
            and member is not Demo
            and member.__module__ == module.__name__
        )

    return sorted(result, key=lambda demo: demo.get_title())

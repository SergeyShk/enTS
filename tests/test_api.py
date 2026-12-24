"""Rules of the public signatures, so that an option can be added or moved without breaking a
call"""

import dataclasses
import importlib
import inspect
import pkgutil

import ents


def _public_callables():
    """Public functions, constructors and methods defined in the modules of the package, by full
    name; the inherited and re-exported ones are the core's"""
    for info in pkgutil.walk_packages(ents.__path__, "ents."):
        module = importlib.import_module(info.name)
        for name, value in vars(module).items():
            if name.startswith("_") or getattr(value, "__module__", None) != module.__name__:
                continue
            if inspect.isfunction(inspect.unwrap(value)):
                yield f"{module.__name__}.{name}", value
            elif inspect.isclass(value) and not (
                issubclass(value, (tuple, BaseException)) or dataclasses.is_dataclass(value)
            ):
                if "__init__" in vars(value):
                    yield f"{module.__name__}.{name}.__init__", value.__init__
                for attr, member in vars(value).items():
                    function = getattr(member, "__func__", member)
                    if not attr.startswith("_") and inspect.isfunction(function):
                        yield f"{module.__name__}.{name}.{attr}", function


def test_options_are_keyword_only():
    """A parameter with a default is passed by name"""
    positional = {}
    for name, function in _public_callables():
        found = [
            parameter.name
            for parameter in inspect.signature(function).parameters.values()
            if parameter.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
            and parameter.default is not inspect.Parameter.empty
        ]
        if found:
            positional[name] = found
    assert positional == {}

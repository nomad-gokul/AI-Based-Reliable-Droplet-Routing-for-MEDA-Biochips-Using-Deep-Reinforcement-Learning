"""Router registry: `@register` a Router subclass, then score it by name."""
from __future__ import annotations

_REGISTRY: dict[str, type] = {}


def register(cls):
    name = getattr(cls, "name", "")
    if not name:
        raise ValueError(f"{cls.__name__} needs a non-empty `name`")
    if name in _REGISTRY and _REGISTRY[name] is not cls:
        raise ValueError(f"a router named {name!r} is already registered")
    _REGISTRY[name] = cls
    return cls


def get_router(name: str):
    try:
        return _REGISTRY[name]()
    except KeyError:
        raise KeyError(f"unknown router {name!r}; available: {', '.join(sorted(_REGISTRY))}") from None


def available_routers(kind=None):
    """Registered router names; kind "single" or "multi" keeps only routers of that kind."""
    return sorted(n for n, c in _REGISTRY.items() if kind is None or getattr(c, "kind", "single") == kind)

"""Submódulo de versiones del modelo (cada versión vive en su propio archivo y se importa aquí)."""

from p1_modelo.registry import REGISTRY


def load_all_models():
    """Importa todos los módulos de versión para poblar REGISTRY."""
    from p1_modelo.models import brisa_v0  # noqa: F401
    from p1_modelo.models import brisa_v1  # noqa: F401
    from p1_modelo.models import brisa_v1_2  # noqa: F401
    from p1_modelo.models import lit_petters2007  # noqa: F401
    from p1_modelo.models import lit_manwell1993  # noqa: F401
    return REGISTRY

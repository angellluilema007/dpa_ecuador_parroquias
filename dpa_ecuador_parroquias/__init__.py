"""dpa_ecuador_parroquias — Librería estándar de Parroquias de Ecuador (1,035).

Flujo principal:
    from dpa_ecuador_parroquias import ParroquiasGISClient

    gis = ParroquiasGISClient(repo="angellluilema007/dpa_ecuador_parroquias")
    zona = gis.seleccionar_provincia("Chimborazo")
    guamote = gis.seleccionar_canton("Guamote", provincia="Chimborazo")
"""

from .client import (
    ParroquiasGISClient,
    ZonaParroquial,
    cargar_parroquias,
    obtener_manifest,
    seleccionar_canton,
    seleccionar_provincia,
)

__version__ = "1.0.0"
__all__ = [
    "ParroquiasGISClient",
    "ZonaParroquial",
    "seleccionar_provincia",
    "seleccionar_canton",
    "cargar_parroquias",
    "obtener_manifest",
    "__version__",
]

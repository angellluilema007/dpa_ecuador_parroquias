# DPA Ecuador - Parroquias

Paquete Python y conjunto de datos geoespaciales con las **1.035 parroquias urbanas y rurales del Ecuador**, homologadas a la División Político-Administrativa (DPA) del INEC y complementadas con métricas censales MGN26.

[![Python](https://img.shields.io/badge/python-%3E%3D3.9-blue.svg)](https://www.python.org/)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green.svg)](./LICENSE)
[![Datos EPSG:4326](https://img.shields.io/badge/CRS-EPSG%3A4326-orange.svg)](./manifest.json)

---

## Contenido

- 1.035 registros parroquiales (clasificados en `TIPO`: `URBANA` y `RURAL`).
- Geometrías en formato **FlatGeobuf**.
- Sistema de referencia `EPSG:4326`.
- Filtros por provincia, cantón y parroquia.
- Clasificación y filtro de parroquias urbanas y rurales mediante el campo `TIPO`.
- Métricas censales MGN26.
- Exportación directa a GeoPackage para QGIS.
- Caché local automática para uso sin conexión.

## Instalación

Instale el paquete directamente desde GitHub:

```bash
pip install "git+https://github.com/angellluilema007/dpa_ecuador_parroquias.git"
```

Para actualizar una instalación existente:

```bash
pip install --upgrade --force-reinstall "git+https://github.com/angellluilema007/dpa_ecuador_parroquias.git"
```

## Uso básico

```python
from dpa_ecuador_parroquias import ParroquiasGISClient

gis = ParroquiasGISClient(
    repo="angellluilema007/dpa_ecuador_parroquias",
)
```

### Cargar todas las parroquias

```python
parroquias = gis.parroquias()
print(parroquias.shape)
print(parroquias.crs)
```

### Seleccionar una provincia

```python
provincia = gis.seleccionar_provincia("Nombre de provincia")

print(provincia.resumen())
print(provincia.listar_parroquias())
```

Para reproyectar al sistema de referencia deseado:

```python
provincia = gis.seleccionar_provincia("Nombre de provincia", crs=32717)
```

### Seleccionar un cantón

```python
canton = gis.seleccionar_canton(
    "Nombre del canton",
    provincia="Nombre de provincia",
)

print(canton.resumen())
```

### Filtrar por parroquia

```python
zona = gis.parroquias(
    provincia="Nombre de provincia",
    canton="Nombre del canton",
    parroquia="Nombre de parroquia",
)
```

Los filtros aceptan nombres o códigos DPA. La comparación no distingue mayúsculas, minúsculas ni tildes.

Para filtrar por clasificación:

```python
parroquias_urbanas = gis.parroquias(tipo="URBANA")
parroquias_rurales = gis.parroquias(tipo="RURAL")
```

### Exportar a GeoPackage

```python
provincia.guardar_gpkg("provincia.gpkg")
canton.guardar_gpkg("canton.gpkg")
```

## API disponible

| Objeto o función | Descripción |
|---|---|
| `ParroquiasGISClient` | Cliente principal para descargar, filtrar y guardar datos. |
| `ZonaParroquial` | Resultado filtrado con resumen, listado y exportación. |
| `cargar_parroquias()` | Carga el GeoDataFrame completo o filtrado. |
| `seleccionar_provincia()` | Devuelve una provincia como `ZonaParroquial`. |
| `seleccionar_canton()` | Devuelve un cantón como `ZonaParroquial`. |
| `obtener_manifest()` | Obtiene el manifiesto del conjunto de datos. |

Ejemplo mediante las funciones directas:

```python
from dpa_ecuador_parroquias import cargar_parroquias

gdf = cargar_parroquias(
    provincia="Nombre de provincia",
    canton="Nombre del canton",
    parroquia="Nombre de parroquia",
    tipo="URBANA",
    repo="angellluilema007/dpa_ecuador_parroquias",
)
```

## Uso local sin descarga de datos

Al instalar el paquete incluido en este repositorio, el cliente detecta automáticamente los archivos locales. Si se utiliza una copia fuera del paquete, puede indicar su ubicación:

```python
gis = ParroquiasGISClient(local_dir="./dpa_ecuador_parroquias")
```

Los datos descargados desde GitHub se guardan automáticamente en:

```text
~/.cache/dpa_ecuador_parroquias/
```

## Uso en QGIS

### Carga directa

Puede abrir la capa mediante la dirección HTTP(S):

```text
https://raw.githubusercontent.com/angellluilema007/dpa_ecuador_parroquias/main/data/parroquias.fgb
```

En QGIS:

1. Abra **Capa > Agregar capa > Agregar capa vectorial**.
2. Seleccione el protocolo **HTTP(S)/OGC API - Recursos**.
3. Pegue la URL anterior.
4. Pulse **Agregar**.

### Selector por provincia

Abra la consola de Python de QGIS con `Ctrl+Alt+P` y ejecute:

```python
import urllib.request

url = "https://raw.githubusercontent.com/angellluilema007/dpa_ecuador_parroquias/main/qgis/cargar_parroquias_qgis.py"
exec(urllib.request.urlopen(url).read().decode("utf-8"))
```

También puede descargar el proyecto QGIS disponible en `qgis/Ecuador_Parroquias_Online.qlr`.

## Datos y atributos

El archivo principal es [data/parroquias.fgb](./data/parroquias.fgb). Su catálogo técnico está definido en [manifest.json](./manifest.json).

Campos incluidos:

| Campo | Descripción |
|---|---|
| `DPA_PROVIN`, `DPA_DESPRO` | Código y nombre de la provincia. |
| `DPA_CANTON`, `DPA_DESCAN` | Código y nombre del cantón. |
| `DPA_PARROQ`, `DPA_DESPAR` | Código y nombre de la parroquia. |
| `TIPO` | Clasificación urbana o rural (`URBANA` / `RURAL`). |
| `REGION` | Región geográfica. |
| `AREA_KM2` | Área aproximada en kilómetros cuadrados. |
| `POB_MGN26` | Población MGN26. |
| `VIV_MGN26` | Viviendas MGN26. |
| `CELD_POB` | Celdas de población. |
| `CENT_POB` | Centros poblados. |
| `LOC_PRINC` | Localidades principales. |
| `AREAS_AMZ` | Áreas amazónicas. |
| `EDIF_RES` | Edificaciones residenciales. |
| `DENS_KM2` | Densidad por kilómetro cuadrado. |
| `PCT_POB_CN` | Porcentaje de población censal. |
| `PCT_GEN_OI` | Peso de generación $O_i$. |

## Estructura del proyecto

```text
dpa_ecuador_parroquias/
├── data/
│   └── parroquias.fgb
├── dpa_ecuador_parroquias/
│   ├── __init__.py
│   └── client.py
├── qgis/
│   ├── Ecuador_Parroquias_Online.qlr
│   └── cargar_parroquias_qgis.py
├── manifest.json
├── pyproject.toml
├── LICENSE
├── POLITICAS_DE_USO.md
└── README.md
```

## Requisitos

- Python 3.9 o superior.
- GeoPandas 0.14 o superior.
- Conexión a Internet para usar el modo de descarga remota la primera vez.

## Fuente y atribución

Los datos están homologados con la División Político-Administrativa del INEC y complementados con información MGN26. Consulte las condiciones completas de uso en [POLITICAS_DE_USO.md](./POLITICAS_DE_USO.md).

## Licencia

Este proyecto se distribuye bajo la [Licencia MIT](./LICENSE).

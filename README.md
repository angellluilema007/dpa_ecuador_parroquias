# `dpa_ecuador_parroquias` — Librería Estándar de Parroquias de Ecuador (`13.14 MB`)

Paquete independiente y liviano listo para **GitHub** con las **1,030 parroquias del Ecuador** (`EPSG:4326`), homologadas a la División Político-Administrativa (`DPA`) del INEC + métricas censales **MGN26** (población, viviendas, centros poblados, edificaciones y peso de generación $O_i$).

---

## 1. Estructura del repositorio (`~13.2 MB`)

```text
dpa_ecuador_parroquias/
├── data/
│   └── parroquias.fgb                     # 13.14 MB (1,030 parroquias, EPSG:4326)
├── dpa_ecuador_parroquias/                # Librería Python (online + caché offline)
│   ├── __init__.py
│   └── client.py
├── qgis/
│   ├── Ecuador_Parroquias_Online.qlr      # Carga las 1,030 parroquias en 1 clic
│   └── cargar_parroquias_qgis.py          # Selector desplegable por provincia en QGIS
├── manifest.json                          # Catálogo con versión y SHA-256
├── pyproject.toml                         # Instalable vía pip desde GitHub
├── LICENSE                                # Licencia MIT
├── POLITICAS_DE_USO.md                    # Políticas de uso y atribución
├── .gitignore
└── README.md
```

---

## 2. Atributos incluidos (`18` campos)
`DPA_PROVIN`, `DPA_DESPRO`, `DPA_CANTON`, `DPA_DESCAN`, `DPA_PARROQ`, `DPA_DESPAR`, `REGION`, `AREA_KM2`, `POB_MGN26`, `VIV_MGN26`, `CELD_POB`, `CENT_POB`, `LOC_PRINC`, `AREAS_AMZ`, `EDIF_RES`, `DENS_KM2`, `PCT_POB_CN`, `PCT_GEN_OI`.

---

## 3. Subir a GitHub

```bash
cd "10.- ecuador-dpa-gis/dpa_ecuador_parroquias"
git init
git add .
git commit -m "v1.0.0: Librería estándar dpa_ecuador_parroquias (1,030 parroquias)"
git branch -M main
git remote add origin https://github.com/angellluilema007/dpa_ecuador_parroquias.git
git push -u origin main
```

---

## 4. Usar en tu App de Escritorio (Python)

```bash
pip install "git+https://github.com/angellluilema007/dpa_ecuador_parroquias.git"
```

```python
from dpa_ecuador_parroquias import ParroquiasGISClient

gis = ParroquiasGISClient(repo="angellluilema007/dpa_ecuador_parroquias")

# Escoger todas las parroquias de una provincia
zona = gis.seleccionar_provincia("Chimborazo", crs=32717)
print(zona.resumen())

# Escoger las parroquias de un cantón específico (ej. Guamote)
guamote = gis.seleccionar_canton("Guamote", provincia="Chimborazo")
print(guamote.listar_parroquias())
```

---

## 5. Usar en QGIS (en línea)

- **Escoger 1 provincia como grupo:** en Consola de Python de QGIS (`Ctrl+Alt+P`), ejecuta:
```python
import urllib.request
exec(urllib.request.urlopen("https://raw.githubusercontent.com/angellluilema007/dpa_ecuador_parroquias/main/qgis/cargar_parroquias_qgis.py").read().decode("utf-8"))
```
- **Por URL directa (`Protocolo: HTTP(S)`):**
  `https://raw.githubusercontent.com/angellluilema007/dpa_ecuador_parroquias/main/data/parroquias.fgb`

---

## 6. Licencia y Políticas de Uso
- **Licencia:** [MIT License](./LICENSE)
- **Políticas de uso y atribución (INEC / OSM ODbL):** [POLITICAS_DE_USO.md](./POLITICAS_DE_USO.md)

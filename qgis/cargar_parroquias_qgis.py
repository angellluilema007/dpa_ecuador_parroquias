"""Script rápido para Consola de Python de QGIS:
Abre una ventana desplegable para escoger una provincia y carga en línea desde GitHub
SOLO las parroquias de esa provincia dentro de un grupo propio, con zoom automático.
"""

from qgis.PyQt.QtWidgets import QInputDialog
from qgis.core import QgsProject, QgsVectorLayer

REPO = "angellluilema007/dpa_ecuador_parroquias"
BRANCH = "main"
URL_PARROQUIAS = f"/vsicurl/https://raw.githubusercontent.com/{REPO}/{BRANCH}/data/parroquias.fgb"

PROVINCIAS = [
    "01 - AZUAY", "02 - BOLÍVAR", "03 - CAÑAR", "04 - CARCHI",
    "05 - COTOPAXI", "06 - CHIMBORAZO", "07 - EL ORO", "08 - ESMERALDAS",
    "09 - GUAYAS", "10 - IMBABURA", "11 - LOJA", "12 - LOS RÍOS",
    "13 - MANABÍ", "14 - MORONA SANTIAGO", "15 - NAPO", "16 - PASTAZA",
    "17 - PICHINCHA", "18 - TUNGURAHUA", "19 - ZAMORA CHINCHIPE", "20 - GALÁPAGOS",
    "21 - SUCUMBÍOS", "22 - ORELLANA", "23 - SANTO DOMINGO DE LOS TSÁCHILAS", "24 - SANTA ELENA",
]

eleccion, ok = QInputDialog.getItem(
    iface.mainWindow(),
    "Ecuador Parroquias GIS",
    "Escoge la provincia cuyas parroquias vas a trabajar:",
    PROVINCIAS,
    5,  # Chimborazo por defecto
    False,
)

if ok and eleccion:
    cod, nombre = eleccion.split(" - ", 1)
    lyr_urb = QgsVectorLayer(URL_PARROQUIAS, f"{cod}_{nombre}_Parroquias_Urbanas", "ogr")
    lyr_rur = QgsVectorLayer(URL_PARROQUIAS, f"{cod}_{nombre}_Parroquias_Rurales", "ogr")
    lyr_urb.setSubsetString(f"\"DPA_PROVIN\" = '{cod}' AND \"TIPO\" = 'URBANA'")
    lyr_rur.setSubsetString(f"\"DPA_PROVIN\" = '{cod}' AND \"TIPO\" = 'RURAL'")

    project = QgsProject.instance()
    root = project.layerTreeRoot()
    grupo = root.addGroup(f"Parroquias: {cod} - {nombre}")
    project.addMapLayer(lyr_urb, False)
    project.addMapLayer(lyr_rur, False)
    grupo.addLayer(lyr_urb)
    grupo.addLayer(lyr_rur)

    iface.setActiveLayer(lyr_rur)
    iface.zoomToActiveLayer()

# Políticas de Uso, Atribución y Descargo de Responsabilidad (`dpa_ecuador_parroquias`)

> **Última actualización:** Diciembre 2026  
> **Versión del paquete:** `1.0.0`

---

## 1. Objeto y alcance
El repositorio **`dpa_ecuador_parroquias`** provee una librería geoespacial estandarizada de las **1,035 parroquias urbanas y rurales del Ecuador** (`EPSG:4326`), homologadas con códigos DPA del INEC y métricas censales de generación de viajes del Marco Geoestadístico Nacional (`MGN26`), para consumo en **QGIS** y **aplicaciones de escritorio / Python**.

---

## 2. Licenciamiento y atribución obligatoria
- **Código fuente (`dpa_ecuador_parroquias/`, scripts QGIS, documentación):** **Licencia MIT** ([`LICENSE`](./LICENSE)).
- **Datos estadísticos y códigos DPA:** **INEC** (Instituto Nacional de Estadística y Censos del Ecuador — Marco Geoestadístico Nacional `MGN26` y División Político-Administrativa `DPA`).
- **Geometrías parroquiales actualizadas:** **OpenStreetMap (OSM)** bajo licencia **ODbL** (*Open Database License*). Atribución requerida: `© Colaboradores de OpenStreetMap (ODbL)`.

---

## 3. Descargo de responsabilidad técnica y legal
1. **Carácter referencial:** Las geometrías y cifras son de uso técnico y referencial para planificación, modelación territorial y estudios de movilidad. **No sustituyen** los límites oficiales legales emitidos por el **CONALI**, **IGM** o **INEC**.
2. **Sin garantía implícita:** Se distribuye *"tal cual"* (*"as is"*), conforme a la Licencia MIT.

---

## 4. Buenas prácticas de consumo y privacidad
- En aplicaciones de escritorio utilice siempre la **caché local automática** y valide integridad mediante `manifest.json` (`SHA-256`).
- En QGIS utilice el formato `.fgb` en *streaming* HTTP o el selector `cargar_parroquias_qgis.py`.
- El paquete contiene exclusivamente **límites territoriales e indicadores agregados**; no contiene datos personales sujetos a la LOPDP.

"""Cliente estándar para cargar las 1,035 Parroquias de Ecuador desde GitHub
(con caché local automática) o desde disco local, filtrando por provincia o cantón.
"""

from __future__ import annotations

import hashlib
import json
import os
import unicodedata
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import geopandas as gpd
import pandas as pd

DEFAULT_CACHE_DIR = Path.home() / ".cache" / "dpa_ecuador_parroquias"
LOCAL_REPO_ROOT = Path(__file__).resolve().parent.parent


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _norm(val: str) -> str:
    s = unicodedata.normalize("NFKD", str(val)).encode("ascii", "ignore").decode("ascii")
    return " ".join(s.upper().strip().split())


@dataclass
class ZonaParroquial:
    """Contenedor con las parroquias filtradas de la provincia o cantón seleccionado."""

    nivel: str
    codigo: str
    nombre: str
    parroquias: gpd.GeoDataFrame

    def resumen(self) -> dict:
        df = self.parroquias
        return {
            "NIVEL": self.nivel,
            "CODIGO": self.codigo,
            "NOMBRE": self.nombre,
            "PARROQUIAS": int(len(df)),
            "POB_MGN26": int(df["POB_MGN26"].sum()) if "POB_MGN26" in df.columns else 0,
            "VIV_MGN26": int(df["VIV_MGN26"].sum()) if "VIV_MGN26" in df.columns else 0,
            "CENT_POB": int(df["CENT_POB"].sum()) if "CENT_POB" in df.columns else 0,
            "AREA_KM2": round(float(df["AREA_KM2"].sum()), 2) if "AREA_KM2" in df.columns else 0.0,
            "CRS": str(df.crs),
        }

    def listar_parroquias(self) -> pd.DataFrame:
        cols = [
            c for c in [
                "DPA_CANTON", "DPA_DESCAN", "DPA_PARROQ", "DPA_DESPAR", "TIPO",
                "POB_MGN26", "VIV_MGN26", "CENT_POB", "PCT_GEN_OI", "AREA_KM2",
            ] if c in self.parroquias.columns
        ]
        return self.parroquias[cols].reset_index(drop=True)

    def guardar_gpkg(self, destino: str | Path) -> Path:
        """Exporta las parroquias seleccionadas a un GeoPackage listo para QGIS."""
        out = Path(destino)
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists():
            out.unlink()
        self.parroquias.to_file(out, layer="parroquias", driver="GPKG")
        return out


class ParroquiasGISClient:
    """Cliente reutilizable para apps de escritorio y scripts Python.

    Ejemplos:
        gis = ParroquiasGISClient(repo="angellluilema007/dpa_ecuador_parroquias")
        zona = gis.seleccionar_provincia("Chimborazo", crs=32717)
        guamote = gis.seleccionar_canton("Guamote", provincia="Chimborazo")
    """

    def __init__(
        self,
        repo: Optional[str] = None,
        branch: str = "main",
        token: Optional[str] = None,
        local_dir: Optional[str | Path] = None,
        cache_dir: Optional[str | Path] = None,
    ) -> None:
        self.repo = repo or os.environ.get("ECUADOR_PARROQUIAS_REPO")
        self.branch = branch
        self.token = token or os.environ.get("ECUADOR_GIS_TOKEN")
        self.cache_dir = Path(cache_dir) if cache_dir else DEFAULT_CACHE_DIR

        if local_dir is not None:
            self.local_dir: Optional[Path] = Path(local_dir)
        elif not self.repo and (LOCAL_REPO_ROOT / "manifest.json").exists():
            self.local_dir = LOCAL_REPO_ROOT
        else:
            self.local_dir = None

    def _raw_url(self, rel_path: str) -> str:
        if not self.repo:
            raise ValueError(
                "Debes indicar `repo='usuario/repositorio'` (o variable ECUADOR_PARROQUIAS_REPO) "
                "o `local_dir` con la copia local del paquete."
            )
        return f"https://raw.githubusercontent.com/{self.repo}/{self.branch}/{rel_path.lstrip('/')}"

    def _download(self, rel_path: str, expected_sha256: Optional[str] = None, force: bool = False) -> Path:
        dest = self.cache_dir / rel_path
        if dest.exists() and not force:
            if not expected_sha256 or _sha256(dest) == expected_sha256:
                return dest

        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(self._raw_url(rel_path))
        if self.token:
            req.add_header("Authorization", f"token {self.token}")
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())

        if expected_sha256 and _sha256(dest) != expected_sha256:
            dest.unlink(missing_ok=True)
            raise ValueError(f"Checksum SHA-256 inválido al descargar {rel_path}")
        return dest

    def manifest(self, force_refresh: bool = False) -> dict:
        if self.local_dir and (self.local_dir / "manifest.json").exists():
            return json.loads((self.local_dir / "manifest.json").read_text(encoding="utf-8"))
        p = self._download("manifest.json", force=force_refresh)
        return json.loads(p.read_text(encoding="utf-8"))

    def layer_path(self, force_refresh: bool = False) -> Path:
        m = self.manifest(force_refresh=force_refresh)
        meta = m["layers"]["parroquias"]
        rel = meta["path"]
        if self.local_dir and (self.local_dir / rel).exists():
            return self.local_dir / rel
        return self._download(rel, expected_sha256=meta.get("sha256"), force=force_refresh)

    def parroquias(
        self,
        provincia: Optional[str] = None,
        canton: Optional[str] = None,
        parroquia: Optional[str] = None,
        tipo: Optional[str] = None,
        crs: Optional[int | str] = None,
    ) -> gpd.GeoDataFrame:
        gdf = gpd.read_file(self.layer_path())
        if provincia:
            q = _norm(provincia)
            mask = (gdf["DPA_PROVIN"] == q.zfill(2)) | (gdf["DPA_DESPRO"].map(_norm) == q)
            gdf = gdf[mask].copy()
        if canton:
            q = _norm(canton)
            mask = (gdf["DPA_CANTON"] == q.zfill(4)) | (gdf["DPA_DESCAN"].map(_norm) == q)
            gdf = gdf[mask].copy()
        if parroquia:
            q = _norm(parroquia)
            mask = (gdf["DPA_PARROQ"] == q.zfill(6)) | (gdf["DPA_DESPAR"].map(_norm) == q)
            gdf = gdf[mask].copy()
        if tipo and "TIPO" in gdf.columns:
            gdf = gdf[gdf["TIPO"].map(_norm) == _norm(tipo)].copy()
        if crs:
            gdf = gdf.to_crs(crs)
        return gdf.sort_values(["DPA_PROVIN", "DPA_CANTON", "DPA_PARROQ", "DPA_DESPAR"]).reset_index(drop=True)

    def listar_provincias(self) -> pd.DataFrame:
        gdf = gpd.read_file(self.layer_path())
        return (
            gdf.groupby(["DPA_PROVIN", "DPA_DESPRO", "REGION"], as_index=False)
            .agg(PARROQUIAS=("DPA_DESPAR", "count"), POB_MGN26=("POB_MGN26", "sum"))
            .sort_values("DPA_PROVIN")
            .reset_index(drop=True)
        )

    def seleccionar_provincia(self, provincia: str, crs: Optional[int | str] = None) -> ZonaParroquial:
        gdf = self.parroquias(provincia=provincia, crs=crs)
        if gdf.empty:
            raise ValueError(f"Provincia no encontrada: '{provincia}'")
        row = gdf.iloc[0]
        return ZonaParroquial(
            nivel="PROVINCIA",
            codigo=str(row["DPA_PROVIN"]),
            nombre=str(row["DPA_DESPRO"]),
            parroquias=gdf,
        )

    def seleccionar_canton(
        self,
        canton: str,
        provincia: Optional[str] = None,
        crs: Optional[int | str] = None,
    ) -> ZonaParroquial:
        gdf = self.parroquias(provincia=provincia, canton=canton, crs=crs)
        if gdf.empty:
            raise ValueError(f"Cantón no encontrado: '{canton}'")
        row = gdf.iloc[0]
        return ZonaParroquial(
            nivel="CANTON",
            codigo=str(row["DPA_CANTON"]),
            nombre=str(row["DPA_DESCAN"]),
            parroquias=gdf,
        )


def obtener_manifest(repo: Optional[str] = None, branch: str = "main", local_dir: Optional[str | Path] = None) -> dict:
    return ParroquiasGISClient(repo=repo, branch=branch, local_dir=local_dir).manifest()


def cargar_parroquias(
    provincia: Optional[str] = None,
    canton: Optional[str] = None,
    parroquia: Optional[str] = None,
    tipo: Optional[str] = None,
    crs: Optional[int | str] = None,
    repo: Optional[str] = None,
    branch: str = "main",
    local_dir: Optional[str | Path] = None,
) -> gpd.GeoDataFrame:
    return ParroquiasGISClient(repo=repo, branch=branch, local_dir=local_dir).parroquias(
        provincia=provincia, canton=canton, parroquia=parroquia, tipo=tipo, crs=crs
    )


def seleccionar_provincia(
    provincia: str,
    crs: Optional[int | str] = None,
    repo: Optional[str] = None,
    branch: str = "main",
    local_dir: Optional[str | Path] = None,
) -> ZonaParroquial:
    return ParroquiasGISClient(repo=repo, branch=branch, local_dir=local_dir).seleccionar_provincia(
        provincia=provincia, crs=crs
    )


def seleccionar_canton(
    canton: str,
    provincia: Optional[str] = None,
    crs: Optional[int | str] = None,
    repo: Optional[str] = None,
    branch: str = "main",
    local_dir: Optional[str | Path] = None,
) -> ZonaParroquial:
    return ParroquiasGISClient(repo=repo, branch=branch, local_dir=local_dir).seleccionar_canton(
        canton=canton, provincia=provincia, crs=crs
    )

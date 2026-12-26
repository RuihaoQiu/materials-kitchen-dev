"""The source catalog: one Source object per catalog entry, keyed by source ID."""

import json

from alab.paths import DATA_DIR
from alab.sources.aflow import Aflow
from alab.sources.base import FolderSource, HttpSource, Pending, Source
from alab.sources.cod import Cod
from alab.sources.cp2k_data import Cp2kData
from alab.sources.folders import Uploads, VaspPotcar
from alab.sources.http import Sample
from alab.sources.icsd import Icsd
from alab.sources.kim import OpenKim
from alab.sources.materials_cloud import MaterialsCloud
from alab.sources.mp import MaterialsProject
from alab.sources.mptrj import Mptrj
from alab.sources.nep import Nep
from alab.sources.nist import Nist
from alab.sources.nomad import Nomad
from alab.sources.published import Published

__all__ = ["CATALOG", "FolderSource", "HttpSource", "Pending", "Sample", "Source", "get"]

SOURCE_TYPES: dict[str, type[Source]] = {
    "mp": MaterialsProject,
    "icsd": Icsd,
    "cod": Cod,
    "aflow": Aflow,
    "nomad": Nomad,
    "materials-cloud": MaterialsCloud,
    "mptrj": Mptrj,
    "published": Published,
    "kim": OpenKim,
    "nist": Nist,
    "nep": Nep,
    "vasp-potcar": VaspPotcar,
    "cp2k-data": Cp2kData,
    "group": FolderSource,
    "local-reference": FolderSource,
    "uploads": Uploads,
}

CATALOG: dict[str, dict] = {
    entry["id"]: entry
    for entry in json.loads((DATA_DIR / "sources.json").read_text(encoding="utf-8"))
}
SOURCES: dict[str, Source] = {
    source_id: SOURCE_TYPES[source_id](entry) for source_id, entry in CATALOG.items()
}


def get(source_id: str) -> Source:
    return SOURCES[source_id]

"""Crystallography Open Database: public CIF files."""

from io import BytesIO

from alab.sources.base import HttpSource
from alab.sources.http import Sample


class Cod(HttpSource):
    def validate(self, sample: Sample) -> None:
        from ase.io import read

        if len(read(BytesIO(sample.payload), format="cif")) == 0:
            raise ValueError("CIF had no atoms")

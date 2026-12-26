"""NOMAD: calculation archive entry metadata."""

from alab.sources.base import JsonSource


class Nomad(JsonSource):
    records_key = "data"

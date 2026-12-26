"""Published datasets: DataCite DOI metadata."""

from alab.sources.base import JsonSource


class Published(JsonSource):
    records_key = "data"

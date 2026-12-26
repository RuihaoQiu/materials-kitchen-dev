"""Materials Cloud: archive record search."""

from typing import Any

from alab.sources.base import JsonSource


class MaterialsCloud(JsonSource):
    def records(self, document: Any) -> Any:
        return document["hits"]["hits"]

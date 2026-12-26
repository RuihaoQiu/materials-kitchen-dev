"""Published NEP models: the pinned upstream model listing."""

from alab.sources.base import MarkerSource


class Nep(MarkerSource):
    marker = b"nep"
    rejects_html = True

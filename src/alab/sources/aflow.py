"""AFLOW: AFLUX metadata API and the prototype encyclopedia on sibling hosts."""

from alab.sources.base import JsonSource


class Aflow(JsonSource):
    extra_hosts = frozenset({"aflowlib.org", "www.aflowlib.org"})

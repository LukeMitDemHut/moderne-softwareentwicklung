"""Application-layer error vocabulary. Policy violations never reach the domain:
a refused authority check says nothing about the journey being invalid."""


class NotPermitted(Exception):
    """Raised when the acting user may not perform the requested command."""

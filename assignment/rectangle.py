from collections.abc import Iterator
from dataclasses import dataclass


@dataclass
class Rectangle:
    length: int
    width: int

    def __iter__(self) -> Iterator[dict[str, int]]:
        yield {"length": self.length}
        yield {"width": self.width}

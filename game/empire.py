from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Empire:
    empire_id: str
    name: str
    color: tuple[int, int, int]
    relations: dict[str, str] = field(default_factory=dict)

    def relation_to(self, other_empire_id: str) -> str:
        if other_empire_id == self.empire_id:
            return "self"
        return self.relations.get(other_empire_id, "neutral")

"""Jira as one Publisher turn sees it: every item, the Sub-task states and the busy Stories."""

from collections.abc import Mapping
from dataclasses import dataclass

from core.trackers.jira.backlog import BacklogItem
from pipeline.publisher.jira_copy.states import Facts, busy_stories, states


@dataclass(frozen=True)
class JiraView:
    items: tuple[BacklogItem, ...]
    states: Mapping[str, str]
    busy: frozenset[str]
    readable: frozenset[str] | None = None  # large project: only these were sent whole

    @property
    def by_key(self) -> dict[str, BacklogItem]:
        return {item.key: item for item in self.items}

    def children(self, key: str) -> list[BacklogItem]:
        return [item for item in self.items if item.parent == key]


def view_of(items: tuple[BacklogItem, ...], facts: Facts) -> JiraView:
    return JiraView(items, states(items, facts), busy_stories(items, facts))

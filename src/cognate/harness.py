"""harness — the witness scaffolding, once instead of thirteen times.

EXTRACTED UNDER BUDGET PRESSURE, WHICH IS THE POINT. `condense` reported the
package 179 lines over its ceiling for the third commit running, and the raise log
in that module says a third consecutive raise should be preceded by pruning rather
than another argument. So this is the pruning: thirteen modules each carried an
identical `check()` and `refuses()` pair plus an identical failure tail, roughly
fourteen lines apiece. It is now here.

That duplication is exactly what the NCD redundancy metric points at, and
extracting it is the difference between a metric that nags and one that is acted
on.

THE ONE OPINION THIS FILE HOLDS: a check that cannot fail measures nothing. So
`refuses` inverts the test — it passes only when the operation RAISES — and the
label reads as the refusal rather than as the attempt. Every guard in this package
is verified by trying to violate it.
"""

from __future__ import annotations

from typing import Any, Callable

__all__ = ["W"]


class W:
    """A witness run: prints as it goes, remembers failures, returns an exit code."""

    __slots__ = ("title", "fails", "count")

    def __init__(self, title: str = "") -> None:
        self.title = title
        self.fails: list[str] = []
        self.count = 0
        if title:
            print(f"\n{title}\n")

    def section(self, name: str) -> None:
        print(f"\n{name}")

    def check(self, label: str, cond: bool, detail: str = "") -> None:
        self.count += 1
        print(("  PASS  " if cond else "  FAIL  ") + label
              + ("" if cond else f" — {detail}"))
        if not cond:
            self.fails.append(label)

    def refuses(self, label: str, fn: Callable[[], Any]) -> None:
        """Passes only if `fn` raises. The guard is struck, not described."""
        try:
            fn()
            self.check(label, False, "the operation was ALLOWED")
        except Exception:
            self.check(label, True)

    def raised(self, fn: Callable[[], Any]) -> BaseException | None:
        """The exception `fn` raises, for asserting its type or message."""
        try:
            fn()
        except BaseException as e:  # noqa: BLE001 — the point is to capture it
            return e
        return None

    def done(self, summary: str = "") -> int:
        print()
        if self.fails:
            print(f"FAILED — {len(self.fails)} of {self.count} check(s):")
            for f in self.fails:
                print("  · " + f)
            return 1
        if summary:
            print(summary)
        return 0

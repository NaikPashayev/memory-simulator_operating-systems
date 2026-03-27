from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Iterable, List, Optional, Tuple


@dataclass
class Segment:
    start: int
    size: int
    owner: Optional[str] = None  # None means free hole
    next: Optional["Segment"] = None

    @property
    def is_free(self) -> bool:
        return self.owner is None

    @property
    def end(self) -> int:
        return self.start + self.size - 1


class MemoryManager:
    def __init__(self, total_size: int = 256) -> None:
        if total_size <= 0:
            raise ValueError("Memory size must be positive.")
        self.total_size = total_size
        self.head = Segment(start=0, size=total_size, owner=None)
        self.last_search: Optional[Segment] = self.head  # for next fit
        self.failed_allocations = 0

    # Utility
    def _iter_segments(self) -> Iterable[Segment]:
        current = self.head
        while current is not None:
            yield current
            current = current.next

    def _find_prev(self, node: Segment) -> Optional[Segment]:
        if self.head is node:
            return None
        current = self.head
        while current and current.next is not node:
            current = current.next
        return current

    def _segments_as_list(self) -> List[Segment]:
        return list(self._iter_segments())

    # Allocation Strategy
    def _find_first_fit(self, size: int) -> Optional[Segment]:
        for seg in self._iter_segments():
            if seg.is_free and seg.size >= size:
                return seg
        return None

    def _find_best_fit(self, size: int) -> Optional[Segment]:
        best = None
        for seg in self._iter_segments():
            if seg.is_free and seg.size >= size:
                if best is None or seg.size < best.size:
                    best = seg
        return best

    def _find_worst_fit(self, size: int) -> Optional[Segment]:
        worst = None
        for seg in self._iter_segments():
            if seg.is_free and seg.size >= size:
                if worst is None or seg.size > worst.size:
                    worst = seg
        return worst

    def _find_next_fit(self, size: int) -> Optional[Segment]:
        segments = self._segments_as_list()
        if not segments:
            return None

        start_index = 0
        if self.last_search in segments:
            start_index = segments.index(self.last_search)

        n = len(segments)
        for step in range(n):
            seg = segments[(start_index + step) % n]
            if seg.is_free and seg.size >= size:
                return seg
        return None

    def _find_hole(self, size: int, rule: str) -> Optional[Segment]:
        rule = rule.lower()
        if rule == "first":
            return self._find_first_fit(size)
        if rule == "next":
            return self._find_next_fit(size)
        if rule == "best":
            return self._find_best_fit(size)
        if rule == "worst":
            return self._find_worst_fit(size)
        raise ValueError(f"Unknown rule: {rule}")

    # Core Memory Operations
    def allocate(self, process: str, size: int, rule: str) -> bool:
        if not process:
            print("[ERROR] Process name cannot be empty.")
            self.dump()
            return False

        if size <= 0:
            print(f"[FAIL] Allocate {size} MB for {process}: invalid size.")
            self.dump()
            return False

        if self._find_process(process) is not None:
            print(f"[FAIL] Allocate {size} MB for {process}: process already exists.")
            self.dump()
            return False

        spot = self._find_hole(size, rule)
        if spot is None:
            self.failed_allocations += 1
            print(f"[FAIL] Allocate {size} MB for {process} using {rule.title()} Fit: no suitable hole.")
            self.dump()
            return False

        if spot.size == size:
            # exact fit
            spot.owner = process
            allocated = spot
        else:
            # split hole into allocated block + remainder hole
            remainder = Segment(
                start=spot.start + size,
                size=spot.size - size,
                owner=None,
                next=spot.next,
            )
            spot.size = size
            spot.owner = process
            spot.next = remainder
            allocated = spot

        if rule.lower() == "next":
            self.last_search = allocated.next if allocated.next is not None else self.head

        print(f"[OK] Allocate {size} MB for {process} using {rule.title()} Fit.")
        self.dump()
        return True

    def release(self, process: str) -> bool:
        target = self._find_process(process)
        if target is None:
            print(f"[FAIL] Terminate {process}: process not found.")
            self.dump()
            return False

        target.owner = None
        self._merge_all_free_segments()

        if self.last_search is None:
            self.last_search = self.head

        print(f"[OK] Terminate {process}.")
        self.dump()
        return True

    def _find_process(self, process: str) -> Optional[Segment]:
        for seg in self._iter_segments():
            if seg.owner == process:
                return seg
        return None

    def _merge_all_free_segments(self) -> None:
        current = self.head
        while current and current.next:
            if current.is_free and current.next.is_free:
                current.size += current.next.size
                current.next = current.next.next
            else:
                current = current.next

    # Reporting / Logging
    def dump(self) -> None:
        parts = []
        for seg in self._iter_segments():
            label = f"Hole:{seg.size}MB" if seg.is_free else f"{seg.owner}:{seg.size}MB"
            parts.append(f"[{seg.start}-{seg.end} {label}]")
        print("Memory:", " -> ".join(parts))
        print()

    def fragmentation_stats(self) -> dict:
        holes = [seg.size for seg in self._iter_segments() if seg.is_free]
        total_free = sum(holes)
        largest_hole = max(holes) if holes else 0
        hole_count = len(holes)

        external_fragmentation = 0.0
        if total_free > 0:
            external_fragmentation = (total_free - largest_hole) / total_free

        allocated_total = sum(seg.size for seg in self._iter_segments() if not seg.is_free)

        return {
            "total_memory": self.total_size,
            "allocated_memory": allocated_total,
            "free_memory": total_free,
            "hole_count": hole_count,
            "largest_hole": largest_hole,
            "external_fragmentation_ratio": external_fragmentation,
            "failed_allocations": self.failed_allocations,
        }

    def print_summary(self, rule: str) -> None:
        stats = self.fragmentation_stats()
        print("=" * 60)
        print(f"Summary for {rule.title()} Fit")
        print("=" * 60)
        print(f"Total memory:                {stats['total_memory']} MB")
        print(f"Allocated memory:            {stats['allocated_memory']} MB")
        print(f"Free memory:                 {stats['free_memory']} MB")
        print(f"Number of holes:             {stats['hole_count']}")
        print(f"Largest free hole:           {stats['largest_hole']} MB")
        print(f"External fragmentation:      {stats['external_fragmentation_ratio']:.2%}")
        print(f"Failed allocations:          {stats['failed_allocations']}")
        print()

    # Workload Execution
    def run_workload(self, workload: Iterable[Tuple[str, ...]], rule: str) -> None:
        print(f"\nRunning {rule.title()} Fit")
        print("-" * 60)
        self.dump()

        for command in workload:
            if not command:
                continue

            op = command[0].lower()

            if op == "get":
                if len(command) != 3:
                    print(f"[FAIL] Invalid allocation command: {command}")
                    self.dump()
                    continue
                process = command[1]
                size = int(command[2])
                self.allocate(process, size, rule)

            elif op == "drop":
                if len(command) != 2:
                    print(f"[FAIL] Invalid deallocation command: {command}")
                    self.dump()
                    continue
                process = command[1]
                self.release(process)

            else:
                print(f"[FAIL] Unknown command: {command}")
                self.dump()

        self.print_summary(rule)


# Workload Parsing
def parse_workload_file(path: str) -> List[Tuple[str, ...]]:
    workload: List[Tuple[str, ...]] = []

    with open(path, "r", encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            parts = line.split()
            op = parts[0].lower()

            if op == "get":
                if len(parts) != 3:
                    raise ValueError(f"Invalid 'get' format on line {line_no}: {line}")
                process = parts[1]
                size = int(parts[2])
                workload.append(("get", process, str(size)))

            elif op == "drop":
                if len(parts) != 2:
                    raise ValueError(f"Invalid 'drop' format on line {line_no}: {line}")
                process = parts[1]
                workload.append(("drop", process))

            else:
                raise ValueError(f"Unknown operation on line {line_no}: {line}")

    return workload


def default_workload() -> List[Tuple[str, ...]]:
    return [
        ("get", "A", "12"),
        ("get", "B", "20"),
        ("get", "C", "18"),
        ("drop", "B"),
        ("get", "D", "10"),
        ("get", "E", "25"),
        ("drop", "A"),
        ("get", "F", "8"),
        ("drop", "C"),
        ("get", "G", "15"),
        ("drop", "D"),
        ("get", "H", "30"),
    ]


# Main
def main() -> None:
    parser = argparse.ArgumentParser(description="Memory Allocation and Management Simulator")
    parser.add_argument(
        "--rule",
        choices=["first", "next", "best", "worst", "all"],
        default="all",
        help="Allocation strategy to use",
    )
    parser.add_argument(
        "--memory",
        type=int,
        default=256,
        help="Total memory size in MB",
    )
    parser.add_argument(
        "--workload",
        type=str,
        help="Path to workload file",
    )

    args = parser.parse_args()

    workload = parse_workload_file(args.workload) if args.workload else default_workload()

    rules = ["first", "next", "best", "worst"] if args.rule == "all" else [args.rule]

    for rule in rules:
        manager = MemoryManager(total_size=args.memory)
        manager.run_workload(workload, rule)


if __name__ == "__main__":
    main()
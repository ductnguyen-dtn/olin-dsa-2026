"""Run the LZ78 compressor on several real inputs with very different
redundancy, and record the actual compression ratio achieved on each. See
docs/lz78_compression.md for the methodology and a real run's results.

Run with (from the assignment_07 directory, with the venv active)::

    PYTHONPATH=src python -m hash_table.benchmark
"""

from __future__ import annotations

import csv
import random
import time
from pathlib import Path
from typing import TypedDict

from hash_table.lz78 import compress

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "fixtures"


class ResultRow(TypedDict):
    input_name: str
    original_bytes: int
    compressed_bytes: int
    ratio: float  # compressed / original; lower is better
    seconds: float


def _random_text(n: int, alphabet_size: int, seed: int) -> bytes:
    rng = random.Random(seed)
    alphabet = bytes(range(97, 97 + alphabet_size))  # 'a', 'b', 'c', ...
    return bytes(rng.choice(alphabet) for _ in range(n))


def _random_bytes(n: int, seed: int) -> bytes:
    rng = random.Random(seed)
    return bytes(rng.randrange(256) for _ in range(n))


def _inputs() -> list[tuple[str, bytes]]:
    alice = (FIXTURES_DIR / "alice_in_wonderland.txt").read_bytes()
    return [
        ("alice_in_wonderland (real English prose)", alice),
        ("alice_in_wonderland_first_10kb", alice[:10_000]),
        ("highly_repetitive ('ab' * 20000)", b"ab" * 20_000),
        ("single_char_run ('x' * 20000)", b"x" * 20_000),
        ("random_text_4_letter_alphabet", _random_text(20_000, 4, seed=0)),
        ("random_text_26_letter_alphabet", _random_text(20_000, 26, seed=0)),
        ("random_bytes_full_alphabet", _random_bytes(20_000, seed=0)),
    ]


def run(output_dir: Path) -> list[ResultRow]:
    rows: list[ResultRow] = []
    for name, data in _inputs():
        start = time.perf_counter()
        compressed = compress(data)
        elapsed = time.perf_counter() - start
        ratio = len(compressed) / len(data) if data else 1.0
        rows.append(
            ResultRow(
                input_name=name,
                original_bytes=len(data),
                compressed_bytes=len(compressed),
                ratio=ratio,
                seconds=elapsed,
            )
        )
        print(f"{name:<45} {len(data):>8} -> {len(compressed):>8} bytes  "
              f"ratio={ratio:.3f}  {elapsed:.3f}s")

    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "compression_results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["input_name", "original_bytes", "compressed_bytes", "ratio", "seconds"]
        )
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main() -> None:
    output_dir = Path(__file__).resolve().parents[2] / "benchmark_data"
    run(output_dir)


if __name__ == "__main__":
    main()

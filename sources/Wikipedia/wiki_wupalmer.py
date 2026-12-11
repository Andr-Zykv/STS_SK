"""
Wu-Palmer similarity of two words over the Slovak Wikipedia category graph.

  1. FindLCS.sql (WORD_A, WORD_B) -> common ancestor categories, nearest first,
     with depth_a / depth_b = edges from each article up to that category.
  2. FindPathFromRoot.sql (WORD_C = candidate LCS, ROOT_CATEGORY) -> its
     distance to the root.

Usage (from the repo root):
    python -m sources.Wikipedia.wiki_wupalmer "pes domáci" "mačka domáca"
    python -m sources.Wikipedia.wiki_wupalmer Pes_domáci Mačka_domáca --root Veda
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
from typing import Any

import pymysql
from dotenv import load_dotenv

from sts_sk import paths

DEFAULT_ROOT = "Základné_kategórie"   # children: Človek, Príroda, Veda, ...


@dataclass(frozen=True)
class WuPalmerResult:
    word_a: str
    word_b: str
    lcs: str
    depth_a: int          # edges from article a up to the LCS
    depth_b: int          # edges from article b up to the LCS
    lcs_root_dist: int    # edges from the LCS up to the root

    @property
    def lcs_depth(self) -> int:
        return self.lcs_root_dist + 1

    @property
    def similarity(self) -> float:
        return 2 * self.lcs_depth / (2 * self.lcs_depth + self.depth_a + self.depth_b)


def to_title(word: str) -> str:
    """'pes domáci' -> 'Pes_domáci' (MediaWiki title form; titles are case-sensitive bytes)."""
    title = word.strip().replace(" ", "_")
    return title[:1].upper() + title[1:]


def load_query(path: Path, placeholders: dict[str, str]) -> str:
    """Read a .sql file and turn quoted placeholders ('WORD_A') into driver
    parameters (%(word_a)s), so words are escaped by the driver, not pasted in."""
    lines = [line for line in path.read_text(encoding="utf-8").splitlines()
             if not line.lstrip().startswith(("--", "#"))]
    sql = "\n".join(lines).strip().rstrip(";")
    sql = sql.replace("%", "%%")   # LIKE wildcards must survive pymysql's %-formatting
    for literal, param in placeholders.items():
        quoted = f"'{literal}'"
        if quoted not in sql:
            raise ValueError(f"{path.name}: placeholder {quoted} not found")
        sql = sql.replace(quoted, f"%({param})s")
    return sql


class WikiWuPalmer:
    def __init__(self, conn: pymysql.connections.Connection[Any], root: str = DEFAULT_ROOT) -> None:
        self.conn = conn
        self.root = root
        self.lcs_sql = load_query(paths.WIKI_FIND_LCS_SQL, {"WORD_A": "word_a", "WORD_B": "word_b"})
        self.root_sql = load_query(paths.WIKI_FIND_PATH_FROM_ROOT_SQL,
                                   {"WORD_C": "word_c", "ROOT_CATEGORY": "root"})
        self._root_dist: dict[str, int | None] = {}   # category -> distance to root (cached)

    def common_ancestors(self, title_a: str, title_b: str) -> list[tuple[str, int, int]]:
        with self.conn.cursor() as cur:
            cur.execute(self.lcs_sql, {"word_a": title_a, "word_b": title_b})
            return [(str(cat), int(da), int(db)) for cat, da, db, _avg in cur.fetchall()]

    def root_distance(self, category: str) -> int | None:
        if category not in self._root_dist:
            with self.conn.cursor() as cur:
                cur.execute(self.root_sql, {"word_c": category, "root": self.root})
                row = cur.fetchone()
            self._root_dist[category] = int(row[1]) if row else None
        return self._root_dist[category]

    def compare(self, title_a: str, title_b: str) -> WuPalmerResult | None:
        """None if the articles share no ancestor that is connected to the root."""
        candidates = self.common_ancestors(title_a, title_b)
        for _, group in groupby(candidates, key=lambda c: c[1] + c[2]):
            reachable = [(cat, da, db, dist) for cat, da, db in group
                         if (dist := self.root_distance(cat)) is not None]
            if reachable:
                cat, da, db, dist = max(reachable, key=lambda r: r[3])
                return WuPalmerResult(title_a, title_b, cat, da, db, dist)
        return None


def connect() -> pymysql.connections.Connection[Any]:
    load_dotenv(paths.ENV_FILE)
    return pymysql.connect(
        host=os.getenv("WIKI_DB_HOST", "localhost"),
        port=int(os.getenv("WIKI_DB_PORT", "3306")),
        user=os.getenv("WIKI_DB_USER", "root"),
        password=os.getenv("WIKI_DB_PASSWORD", ""),
        database=os.getenv("WIKI_DB_NAME", "wikipedia"),
        charset="utf8mb4",
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("word_a")
    ap.add_argument("word_b")
    ap.add_argument("--root", default=DEFAULT_ROOT,
                    help=f"root category, depth 1 (default: {DEFAULT_ROOT})")
    ap.add_argument("--raw", action="store_true",
                    help="use the words as exact page titles (no capitalisation / '_' for spaces)")
    args = ap.parse_args()

    title_a, title_b = (args.word_a, args.word_b) if args.raw else (to_title(args.word_a), to_title(args.word_b))

    if title_a == title_b:
        print(f"{title_a} == {title_b} -> Wu-Palmer = 5.0")
        return

    start = time.perf_counter()
    with connect() as conn:
        result = WikiWuPalmer(conn, root=args.root).compare(title_a, title_b)
    elapsed = time.perf_counter() - start

    if result is None:
        print(f"No common ancestor of '{title_a}' and '{title_b}' connected to '{args.root}' "
              f"(missing/redirect article, or only disconnected categories) [{elapsed:.2f}s]",
              file=sys.stderr)
        sys.exit(1)

    r = result
    print(f"LCS:        {r.lcs}  (depth {r.lcs_depth}, root '{args.root}' = 1)")
    print(f"{r.word_a}: {r.depth_a} below LCS -> depth {r.lcs_depth + r.depth_a}")
    print(f"{r.word_b}: {r.depth_b} below LCS -> depth {r.lcs_depth + r.depth_b}")
    print(f"Wu-Palmer:  {(r.similarity * 4 + 1):.4f}   [{elapsed:.2f}s]")


if __name__ == "__main__":
    main()

"""
Source: caches/concept_cache.json (lemma -> {synonyms, namespace, has_record}),
i.e. exactly the data build_tree_from_concepts() in sts_sk/api_utils.py uses.

That function builds   root -> namespace -> lemma -> synonyms.
Here the same information becomes:

{
  "concepts": {
    "cd:muž": {
      "words":      ["muž", "chlap", ...],   # lemma first, then its synonyms
      "definition": null,                    # CD has no glosses
      "hypernyms":  ["cd-ns:Roly"]           # the lemma's namespace
    },
    "cd-ns:Roly": {
      "words":      ["Roly"],                # label only, NOT in the word index
      "definition": null,
      "hypernyms":  []                       # namespaces are roots (the tree's
    },                                       # implicit "root" is dropped, as in UKC)
    ...
  },
  "words": {
    "chlap": ["cd:chlap", "cd:muž", ...]     # every concept the word appears in
  }
}

Differences from UKC worth knowing:
  * One concept per looked-up lemma (CD is queried by lemma, not by synset),
    so near-duplicate concepts exist (muž ~ chlap) where UKC has one synset.
  * Namespace concepts are taxonomy nodes, not lexical entries, so their label
    is kept in "words" for readability but is not indexed under "words".
  * Lemmas the API knows nothing about (has_record = false) are skipped unless
    --include-missing is given; with it the output mirrors
    build_tree_from_concepts(), which files them under "Nezaradené".

Usage (from the repo root):
    python -m sources.CD.CD_to_json                      # -> sources/CD/cd.json
    python -m sources.CD.CD_to_json out.json --indent 2
    python -m sources.CD.CD_to_json --chain muž          # also print chains
"""

import argparse
import json
import sys
from pathlib import Path
from typing import TypedDict

from sts_sk import paths
from sts_sk.typedefs import ConceptData

DEFAULT_OUTPUT = Path(__file__).resolve().parent / "cd.json"
LEMMA_PREFIX = "cd:"
NAMESPACE_PREFIX = "cd-ns:"


class Concept(TypedDict):
    words: list[str]
    definition: str | None
    hypernyms: list[str]


Concepts = dict[str, Concept]   # concept id -> concept
Words = dict[str, list[str]]    # word -> [concept ids]


def load_concept_cache(path: Path) -> dict[str, ConceptData]:
    with open(path, encoding="utf-8-sig") as f:
        cache: dict[str, ConceptData] = json.load(f)
    return cache


def convert(cache: dict[str, ConceptData], include_missing: bool = False) -> tuple[Concepts, Words]:
    concepts: Concepts = {}
    words: Words = {}

    for lemma, entry in cache.items():
        if not entry["has_record"] and not include_missing:
            continue

        ns_id = NAMESPACE_PREFIX + entry["namespace"]
        if ns_id not in concepts:
            concepts[ns_id] = {"words": [entry["namespace"]], "definition": None, "hypernyms": []}

        concept_id = LEMMA_PREFIX + lemma
        members = [lemma, *(s for s in entry["synonyms"] if s != lemma)]
        concepts[concept_id] = {
            "words": list(dict.fromkeys(members)),   # dedupe, keep order
            "definition": None,
            "hypernyms": [ns_id],
        }

        for word in concepts[concept_id]["words"]:
            ids = words.setdefault(word, [])
            if concept_id not in ids:
                ids.append(concept_id)

    return concepts, words


def hypernym_chains(concepts: Concepts, concept_id: str, _seen: set[str] | None = None) -> list[list[str]]:
    """Every path from concept_id up to a root (same as in UKC_to_json.py)."""
    seen = (_seen or set()) | {concept_id}
    concept = concepts.get(concept_id)
    parents = [h for h in (concept["hypernyms"] if concept else [])
               if h in concepts and h not in seen]
    if not parents:
        return [[concept_id]]
    return [[concept_id, *rest]
            for p in parents
            for rest in hypernym_chains(concepts, p, seen)]


def print_chains(concepts: Concepts, words: Words, word: str) -> None:
    ids = words.get(word)
    if not ids:
        print(f"'{word}' not found")
        return
    for concept_id in ids:
        c = concepts[concept_id]
        print(f"\n{word} [{concept_id}] — {c['definition']}")
        for chain in hypernym_chains(concepts, concept_id):
            print("  " + " -> ".join("/".join(concepts[s]["words"]) or s for s in chain))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json", nargs="?", type=Path, default=DEFAULT_OUTPUT,
                    help=f"output JSON file (default: {DEFAULT_OUTPUT})")
    ap.add_argument("--include-missing", action="store_true",
                    help="also emit lemmas with has_record=false (under 'Nezaradené')")
    ap.add_argument("--chain", metavar="WORD", action="append", default=[],
                    help="print hypernym chains for WORD (repeatable)")
    ap.add_argument("--indent", type=int, default=None,
                    help="pretty-print JSON with this indent")
    args = ap.parse_args()

    cache = load_concept_cache(paths.CONCEPT_CACHE)
    concepts, words = convert(cache, include_missing=args.include_missing)

    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"concepts": concepts, "words": words}, f,
                  ensure_ascii=False, indent=args.indent)

    n_ns = sum(1 for cid in concepts if cid.startswith(NAMESPACE_PREFIX))
    skipped = len(cache) - (len(concepts) - n_ns)
    print(f"{len(concepts) - n_ns} lemma concepts + {n_ns} namespace concepts, "
          f"{len(words)} distinct words ({skipped} lemmas without record skipped) -> {args.json}",
          file=sys.stderr)

    for w in args.chain:
        print_chains(concepts, words, w)


if __name__ == "__main__":
    main()

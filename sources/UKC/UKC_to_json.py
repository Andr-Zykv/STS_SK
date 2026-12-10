"""
Convert UKC-lexicon into a compact JSON
concept graph built on hypernymy.

The output is keyed by concept, with a word index on top:

{
  "concepts": {
    "slk-syn655370": {
      "words":      ["česanie", ...],     # synonyms = all lemmas of the synset
      "definition": "the act of drawing a comb through hair",
      "hypernyms":  ["slk-syn648482"]     # ids of parent concepts
    },
    ...
  },
  "words": {
    "česanie": ["slk-syn655370", ...]     # every concept the word can denote
  }
}

Walking the graph: words[w] -> concept id -> concepts[id]["hypernyms"] -> ...

Usage:
    python3 UKC_to_json.py slk.json
    python3 UKC_to_json.py slk.json --chain [word]   # also print chains
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from typing import TypedDict

from sts_sk import paths


class Concept(TypedDict):
    words: list[str]
    definition: str | None
    hypernyms: list[str]


Concepts = dict[str, Concept]   # synset id -> concept
Words = dict[str, list[str]]    # lemma -> [synset ids]


def parse_lmf(xml_path: str) -> tuple[Concepts, Words]:
    concepts: Concepts = {}
    words: Words = {}

    for _, elem in ET.iterparse(xml_path, events=("end",)):
        tag = elem.tag

        if tag == "LexicalEntry":
            lemma = elem.find("Lemma")
            if lemma is None:
                elem.clear()
                continue
            form = lemma.get("writtenForm")
            if form is None:
                elem.clear()
                continue
            for sense in elem.findall("Sense"):
                syn_id = sense.get("synset")
                if not syn_id:
                    continue
                c = concepts.setdefault(syn_id, _empty_concept())
                if form not in c["words"]:
                    c["words"].append(form)
                ids = words.setdefault(form, [])
                if syn_id not in ids:
                    ids.append(syn_id)
            elem.clear()

        elif tag == "Synset":
            synset_id = elem.get("id")
            if synset_id is None:
                elem.clear()
                continue
            c = concepts.setdefault(synset_id, _empty_concept())

            # Prefer a Slovak definition if one exists, otherwise English.
            defs = {d.get("language"): (d.text or "").strip()
                    for d in elem.findall("Definition")}
            c["definition"] = defs.get("slk") or defs.get("eng") or \
                next(iter(defs.values()), None)

            for rel in elem.findall("SynsetRelation"):
                if rel.get("relType") == "hypernym":
                    target = rel.get("target")
                    if target and target not in c["hypernyms"]:
                        c["hypernyms"].append(target)
            elem.clear()

    return concepts, words


def _empty_concept() -> Concept:
    return {"words": [], "definition": None, "hypernyms": []}


def report_dangling(concepts: Concepts) -> None:
    """Hypernym targets that point outside the file break the chain; warn."""
    missing = {h for c in concepts.values() for h in c["hypernyms"]
               if h not in concepts}
    if missing:
        print(f"warning: {len(missing)} hypernym target(s) not defined in the "
              f"file (chains will stop there)", file=sys.stderr)


def hypernym_chains(concepts: Concepts, syn_id: str, _seen: set[str] | None = None) -> list[list[str]]:
    """Return every path from syn_id up to a root, as lists of synset ids.
    A concept may have several hypernyms, so there can be several paths."""
    seen = (_seen or set()) | {syn_id}
    concept = concepts.get(syn_id)
    parents = [h for h in (concept["hypernyms"] if concept else [])
               if h in concepts and h not in seen]   # skip dangling + cycles
    if not parents:
        return [[syn_id]]
    return [[syn_id, *rest]
            for p in parents
            for rest in hypernym_chains(concepts, p, seen)]


def print_chains(concepts: Concepts, words: Words, word: str) -> None:
    ids = words.get(word)
    if not ids:
        print(f"'{word}' not found")
        return
    for syn_id in ids:
        c = concepts[syn_id]
        print(f"\n{word} [{syn_id}] — {c['definition']}")
        for chain in hypernym_chains(concepts, syn_id):
            print("  " + " -> ".join(
                "/".join(concepts[s]["words"]) or s for s in chain))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json", help="output JSON file")
    ap.add_argument("--chain", metavar="WORD", action="append", default=[],
                    help="print hypernym chains for WORD (repeatable)")
    ap.add_argument("--indent", type=int, default=None,
                    help="pretty-print JSON with this indent")
    args = ap.parse_args()

    concepts, words = parse_lmf(paths.UKC_DIR / "slk.xml")
    report_dangling(concepts)

    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"concepts": concepts, "words": words}, f,
                  ensure_ascii=False, indent=args.indent)

    with_hyp = sum(1 for c in concepts.values() if c["hypernyms"])
    print(f"{len(concepts)} concepts ({with_hyp} with hypernyms), "
          f"{len(words)} distinct words -> {args.json}", file=sys.stderr)

    for w in args.chain:
        print_chains(concepts, words, w)


if __name__ == "__main__":
    main()
"""Shared type aliases used across the package and scripts."""

from typing import Any, Literal, TypedDict

# (sentence1, sentence2, human similarity score)
DatasetRow = tuple[str, str, float]

# Raw JSON returned by the KInIT API endpoints.
JsonDict = dict[str, Any]

# --- Experiment configuration values ---------------------------------------
Matching = Literal["one_to_many", "all_to_all", "element_wise"]
AggMode = Literal["max", "min", "avg"]
Direction = Literal["single", "symmetric"]
SimilarityType = Literal["wupalmer", "spath", "lch"]
IndexWeightType = Literal["linear", "prime", "exponential"]
PowerScope = Literal["local", "global"]
# "cd_basic", "wn", "cd_enhanced_basic", "cd_enhanced_subsumer", "cd_llm", ...
TreeType = str


class ConceptData(TypedDict):
    """Processed concept entry stored in ``caches/concept_cache.json``."""

    synonyms: list[str]
    namespace: str
    has_record: bool


class SimilarityConfig(TypedDict):
    """Keyword arguments of ``compute_similarity`` (minus lemmas and root)."""

    matching: Matching
    word_agg: AggMode | None
    sentence_agg: AggMode
    direction: Direction
    similarity_type: SimilarityType
    power: str
    index_weight_type: IndexWeightType | None
    power_scope: PowerScope
    tree_type: TreeType


class WordAnalysis(TypedDict):
    """Per-word dictionary/WordNet coverage, produced by the coverage scripts."""

    word: str
    lemma: str | None
    has_lemma: bool
    has_concept_entry: bool
    has_category: bool
    category: str | None
    has_synonyms: bool
    synonyms: list[str]
    synonym_count: int
    has_wn_entry: bool
    wn_synset_count: int

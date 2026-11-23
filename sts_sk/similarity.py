from collections.abc import Sequence
from typing import Any

import sympy
from nltk.corpus import wordnet as wn

from .tree import Node
from .typedefs import (
    AggMode,
    Direction,
    IndexWeightType,
    Matching,
    PowerScope,
    SimilarityType,
    TreeType,
)

primes: list[int] = list(sympy.primerange(0,1000))

def one_to_many(
    lemmas1: Sequence[str],
    lemmas2: Sequence[str],
    root: Node,
    similarity_type: SimilarityType,
    tree_type: TreeType,
) -> list[list[float]]:
    result: list[list[float]] = []

    for w1 in lemmas1:
        word_result: list[float] = []

        for w2 in lemmas2:
            score = compute_word_similarity(root, w1, w2, similarity_type, tree_type)
            word_result.append(score)

        result.append(word_result)

    return result

def all_to_all(
    lemmas1: Sequence[str],
    lemmas2: Sequence[str],
    root: Node,
    similarity_type: SimilarityType,
    tree_type: TreeType,
) -> list[float]:
    result: list[float] = []

    for w1 in lemmas1:
        for w2 in lemmas2:
            score = compute_word_similarity(root, w1, w2, similarity_type, tree_type)
            result.append(score)

    return result

def element_wise(
    lemmas1: Sequence[str],
    lemmas2: Sequence[str],
    root: Node,
    similarity_type: SimilarityType,
    tree_type: TreeType,
) -> list[float]:
    result: list[float] = []

    for i in range(min(len(lemmas1), len(lemmas2))):
        score = compute_word_similarity(root, lemmas1[i], lemmas2[i], similarity_type, tree_type)
        result.append(score)

    return result

def aggregate(scores: Sequence[float], mode: AggMode | None) -> float:
    if len(scores) == 0:
        return 0

    if mode == "max":
        return max(scores)
    elif mode == "min":
        return min(scores)
    elif mode == "avg":
        return sum(scores) / len(scores)
    raise ValueError(f"unknown aggregation mode: {mode!r}")

def aggregate_lists(scores: Sequence[Sequence[float]], mode: AggMode | None) -> list[float]:
    result: list[float] = []

    for score in scores:
        result.append(aggregate(score,mode))

    return result

def exponentiate_score(score: float, power: str) -> float:
    try:
        exponent = int(power.replace("power", ""))
    except (AttributeError, ValueError):
        exponent = 1
    return score**exponent

def index_weighted_average(scores: Sequence[float], weight_type: IndexWeightType | None = None) -> float:
    if weight_type not in ["linear", "prime", "exponential"]:
        raise ValueError("weight type must be prime, linear or exponential")

    if not scores:
        return 0

    weighted_sum: float = 0
    weight_sum: float = 0

    if weight_type == "linear":
        for i,score in enumerate(scores):
            weighted_sum += (i+1) * score
            weight_sum += i+1

    elif weight_type == "prime":
        for i,score in enumerate(scores):
            weighted_sum += primes[i] * score
            weight_sum += primes[i]

    elif weight_type == "exponential":
        for i,score in enumerate(scores):
            weighted_sum += 2**(i+1) * score
            weight_sum += 2**(i+1)

    return weighted_sum / weight_sum


def avg(values: Sequence[float]) -> float:
    if len(values) == 0:
        return 0

    return sum(values)/len(values)

def compute_word_similarity(
    root: Node,
    w1: str,
    w2: str,
    similarity_type: SimilarityType,
    tree_type: TreeType,
) -> float:
    w1 = w1.lower()
    w2 = w2.lower()

    if 'cd' in tree_type:
        if similarity_type == "wupalmer":
            return root.wupalmer(w1, w2)
        elif similarity_type == "spath":
            return root.shortest_path(w1, w2)
        elif similarity_type == "lch":
            return root.leacock_chodorow(w1, w2)
        else:
            return 0
    elif tree_type == "wn":
        synsets1 = wn.synsets(w1, lang="slk")
        synsets2 = wn.synsets(w2, lang="slk")

        # nltk synsets are untyped, hence Any
        def similarity_func(s1: Any, s2: Any) -> float:
            if similarity_type == "wupalmer":
                return s1.wup_similarity(s2)
            elif similarity_type == "spath":
                return s1.path_similarity(s2)
            elif similarity_type == "lch":
                return s1.lch_similarity(s2)
            return 0

        result = avg([similarity_func(s1, s2) for s1 in synsets1 for s2 in synsets2 if s1.pos == s2.pos])

        return result
    else:
        raise ValueError(f"tree_type=={tree_type}")

def compute_similarity(
    lemmas1: Sequence[str],
    lemmas2: Sequence[str],
    root: Node,
    matching: Matching,
    word_agg: AggMode | None,
    sentence_agg: AggMode,
    direction: Direction,
    similarity_type: SimilarityType,
    power: str = "power1",
    index_weight_type: IndexWeightType | None = None,
    power_scope: PowerScope = "local",
    tree_type: TreeType = "cd_basic",
) -> float:
    def directional(l1: Sequence[str], l2: Sequence[str]) -> float:

        if matching == "one_to_many":
            nested_scores = one_to_many(l1, l2, root, similarity_type, tree_type)

            if power_scope == "local":
                nested_scores = [[exponentiate_score(s, power) for s in sublist] for sublist in nested_scores]

            word_scores = aggregate_lists(nested_scores, word_agg)

            if index_weight_type:
                final_score = index_weighted_average(word_scores, index_weight_type)
            else:
                final_score = aggregate(word_scores, sentence_agg)

            if power_scope == "global":
                final_score = exponentiate_score(final_score, power)

            return final_score

        elif matching == "all_to_all":
            scores = all_to_all(l1, l2, root, similarity_type, tree_type)

            if power_scope == "local":
                scores = [exponentiate_score(s, power) for s in scores]

            final_score = aggregate(scores, sentence_agg)

            if power_scope == "global":
                final_score = exponentiate_score(final_score, power)

            return final_score

        elif matching == "element_wise":
            scores = element_wise(l1, l2, root, similarity_type, tree_type)

            if power_scope == "local":
                scores = [exponentiate_score(s, power) for s in scores]

            if index_weight_type:
                final_score = index_weighted_average(scores, index_weight_type)
            else:
                final_score = aggregate(scores, sentence_agg)

            if power_scope == "global":
                final_score = exponentiate_score(final_score, power)

            return final_score

        return 0

    if direction == "single":
        return directional(lemmas1, lemmas2)

    elif direction == "symmetric":
        s1 = directional(lemmas1, lemmas2)
        s2 = directional(lemmas2, lemmas1)
        return (s1 + s2) / 2

    return 0

import csv
import json
from typing import Any

from scipy.stats import pearsonr

from sts_sk import paths

with open(paths.EXPERIMENT_SCORES, encoding="utf-8-sig") as f:
    data = json.load(f)

human_scores: list[float] = data["human"]
results: list[list[float]] = data["results"]
configs: list[list[Any]] = data["configs"]

scores: list[tuple[int, float, list[Any]]] = []

for i in range(len(configs)):
    model_scores = results[i]
    r = float(pearsonr(human_scores, model_scores)[0])
    scores.append((i, r, configs[i]))

scores.sort(key=lambda x: x[1], reverse=True)


with open(paths.PEARSON_RESULTS, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f, delimiter=";")

    writer.writerow([
        "pearson",
        "similarity_type",
        "matching",
        "word_agg",
        "sentence_agg",
        "direction",
        "power",
        "index_weight",
        "power_scope",
        "tree_type"
    ])

    for _i, r, config in scores:
        similarity_type, matching, word_agg, sentence_agg, direction, power, index_w, power_scope, tree_type = config

        if index_w is None:
            index_w = "none"

        writer.writerow([
            r,
            similarity_type,
            matching,
            word_agg,
            sentence_agg,
            direction,
            power,
            index_w,
            power_scope,
            tree_type
        ])




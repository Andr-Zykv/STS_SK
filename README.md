# Semantic Sentence Similarity for Slovak

Experimental NLP system for semantic sentence similarity in Slovak language using dynamically generated concept trees and graph-based similarity metrics.

## Overview

The project computes semantic similarity between Slovak sentences using:
- concept hierarchies,
- synonym relationships,
- semantic distance metrics,
- and multiple aggregation strategies.

For every sentence pair, the system dynamically builds a semantic concept tree from extracted lemmas and computes similarity scores between words and sentences.

The implementation includes:
- Wu-Palmer similarity,
- shortest path similarity,
- Leacock-Chodorow similarity,
- multiple matching strategies,
- configurable aggregation methods,
- parameter evaluation using Pearson correlation.

## Project Structure

```text
sts_sk/                    # Core library (import as `from sts_sk.x import ...`)
  paths.py                 #   every file location in one place - edit here, not in scripts
  api_utils.py             #   KInIT Slovak Conceptual Dictionary API client + caching, concept trees
  tree.py                  #   tree structure and similarity metrics
  tree_loader.py           #   loads LLM-enhanced trees
  similarity.py            #   sentence/word similarity computation
  dataset_utils.py         #   dataset loading, original 80/20 split (data/splits/train|test.txt)
  final_split.py           #   final split used by experiments (data/splits/*_final.txt)

scripts/
  setup/                   # One-off data preparation
    populate_cache.py      #   pre-fill API caches for SKLEP
    create_llm_tree.py     #   generate LLM-enhanced trees (needs .env)
    download_wordnet.py    #   install NLTK WordNet + Slovak WordNet
    deambiguate_enhanced_trees.py  # legacy, expects data/llm_trees/trees_raw.json
  experiments/             # Main pipeline
    experiment.py          #   grid search over configurations (train split)
    pearson_eval.py        #   Pearson correlation for every configuration
    final_test.py          #   evaluate best configuration on test split
    final_test_backup.py   #   fuller final test, writes final_test_results.json
  analysis/                # Statistics and plots on experiment results
  coverage/                # Dictionary/WordNet coverage analyses and LaTeX tables

data/
  datasets/                # sick_sk.txt, stsbenchmark_sk.txt, sklep.json
  splits/                  # stored train/test splits
  llm_trees/               # trees_raw_basic.json, trees_raw_subsumer.json
  prompts/                 # LLM prompt templates
  stopwords/               # Slovak stopword lists

caches/                    # Cached KInIT API responses (lets everything run offline)
  concept_cache.json, lemma_cache.json, missing_lemmas.csv
  endpoint_caches/         #   raw /api/concept and /api/extractor responses

results/
  experiments/             # experiment scores, Pearson results, final test results
  coverage/                # coverage CSVs
  tables/                  # generated .tex tables
  plots/                   # boxplots (.eps/.png)

docs/                      # paper (STS.pdf), notes
```

## Similarity Metrics

Implemented semantic similarity metrics:
- Wu-Palmer
- Shortest Path
- Leacock-Chodorow

## Matching Strategies

- one_to_many
- all_to_all
- element_wise

## Aggregation Methods

Word-level aggregation:
- max
- avg
- min

Sentence-level aggregation:
- max
- avg
- min

## Features

- Dynamic semantic concept trees
- Symmetric and directional similarity
- Configurable score exponentiation
- Index-based weighting
- Pearson correlation evaluation
- Stratified dataset split
- Local API response caching

## Requirements

Install dependencies:

```bash
pip install scipy scikit-learn pandas matplotlib requests sympy
```

## API Credentials

The project requires access credentials for the KINIT API.

Create a local file named:

```text
udaje.txt
```

with the following format:

```text
your_email your_password
```

in the repository root. This file is ignored by `.gitignore` and is not included in the repository.

Get the account by registering (free) at https://pojmy.kinit.sk/profile. The same email and
password you use on the website work for the API. API docs: https://pojmy.kinit.sk/api.
You only need credentials for text that is not already in `caches/`.

## Running Experiments

Run scripts as modules from the repository root (in PyCharm you can also just run the file).
Paths are resolved via `sts_sk/paths.py`, so the working directory does not matter otherwise.

```bash
python -m scripts.experiments.experiment       # parameter grid search
python -m scripts.experiments.pearson_eval     # Pearson correlations
python -m scripts.experiments.final_test       # final evaluation
python -m scripts.analysis.analyze_correlation # parameter correlation analysis
```

## Best Configuration

Best experimental configuration achieved approximately:

```text
Pearson ≈ 0.5579
```

using:
- matching = one_to_many
- word aggregation = max
- sentence aggregation = avg
- direction = symmetric
- power = 7
- local exponentiation
- Wu-Palmer similarity

## Notes

The repository contains cached API responses (in `caches/`) to reduce the number of external requests and speed up experiments.

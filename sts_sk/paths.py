"""Single source of truth for every file location in the project.

All paths are absolute (anchored at the repository root), so scripts work
no matter which directory they are launched from.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --- Secrets (gitignored, live in the repo root) ---------------------------
CREDENTIALS_FILE = ROOT / "udaje.txt"   # KInIT login: "email password"
ENV_FILE = ROOT / ".env"                # LLM settings for create_llm_tree.py

# --- Input data ------------------------------------------------------------
DATA_DIR = ROOT / "data"
DATASETS_DIR = DATA_DIR / "datasets"
SICK_SK = DATASETS_DIR / "sick_sk.txt"
STSB_SK = DATASETS_DIR / "stsbenchmark_sk.txt"
SKLEP = DATASETS_DIR / "sklep.json"

SPLITS_DIR = DATA_DIR / "splits"
TRAIN_SPLIT = SPLITS_DIR / "train.txt"
TEST_SPLIT = SPLITS_DIR / "test.txt"
TRAIN_FINAL_SPLIT = SPLITS_DIR / "train_final.txt"
TEST_FINAL_SPLIT = SPLITS_DIR / "test_final.txt"

PROMPTS_DIR = DATA_DIR / "prompts"
STOPWORDS_DIR = DATA_DIR / "stopwords"
STOPWORDS_COMBINED = STOPWORDS_DIR / "slovak_stopwords_combined.txt"

LLM_TREES_DIR = DATA_DIR / "llm_trees"


def llm_trees_file(variant: str) -> Path:
    """LLM-generated tree enhancements, e.g. variant='basic' or 'subsumer'."""
    return LLM_TREES_DIR / f"trees_raw_{variant}.json"


SLK_WORDNET_DIR = DATA_DIR / "slk_wordnet"  # Slovak WordNet files (not in repo)

# --- Caches of KInIT API responses -----------------------------------------
CACHE_DIR = ROOT / "caches"
CONCEPT_CACHE = CACHE_DIR / "concept_cache.json"        # processed concept data per lemma
LEMMA_CACHE = CACHE_DIR / "lemma_cache.json"            # lemmas per sentence
MISSING_LEMMAS = CACHE_DIR / "missing_lemmas.csv"       # lemmas with no dictionary entry
ENDPOINT_CACHE_DIR = CACHE_DIR / "endpoint_caches"
EXTRACTOR_ENDPOINT_CACHE = ENDPOINT_CACHE_DIR / "cache_extractor.json"  # raw /api/extractor responses
CONCEPT_ENDPOINT_CACHE = ENDPOINT_CACHE_DIR / "cache_concept.json"      # raw /api/concept responses

# --- Outputs ---------------------------------------------------------------
RESULTS_DIR = ROOT / "results"

EXPERIMENTS_DIR = RESULTS_DIR / "experiments"
EXPERIMENT_SCORES = EXPERIMENTS_DIR / "experiment_scores_final_final.json"
PEARSON_RESULTS = EXPERIMENTS_DIR / "pearson_results_final_final.csv"
FINAL_TEST_RESULTS = EXPERIMENTS_DIR / "final_test_results.json"
CONFIG_COMPARISON_CSV = EXPERIMENTS_DIR / "config_comparison.csv"

COVERAGE_DIR = RESULTS_DIR / "coverage"
CONCEPT_COVERAGE_JSON = COVERAGE_DIR / "concept_coverage_analysis.json"
CONCEPT_COVERAGE_CSV = COVERAGE_DIR / "concept_coverage_analysis.csv"
COVERAGE_METRICS_SUMMARY = COVERAGE_DIR / "coverage_metrics_summary.csv"
TEMPLATE_METRICS_V2 = COVERAGE_DIR / "template_metrics_v2.csv"
WORD_OCCURRENCE_GRID = COVERAGE_DIR / "word_occurrence_grid.csv"
WORD_FREQUENCY_BINS = COVERAGE_DIR / "word_frequency_bins.csv"
STOPWORD_ANALYSIS = COVERAGE_DIR / "stopword_analysis.csv"

TABLES_DIR = RESULTS_DIR / "tables"
CONFIG_COMPARISON_TEX = TABLES_DIR / "config_comparison.tex"
COVERAGE_COMPARISON_TEX = TABLES_DIR / "coverage_comparison_table.tex"

PLOTS_DIR = RESULTS_DIR / "plots"

# --- Sources ----------------------------------------------------------------
SOURCES_DIR = ROOT / "sources"

UKC_DIR = SOURCES_DIR / "UKC"
CD_DIR = SOURCES_DIR / "CD"
WIKI_DIR = SOURCES_DIR / "Wikipedia"
WIKI_FIND_LCS_SQL = WIKI_DIR / "FindLCS.sql"                    # placeholders WORD_A, WORD_B
WIKI_FIND_PATH_FROM_ROOT_SQL = WIKI_DIR / "FindPathFromRoot.sql"  # placeholders WORD_C, ROOT_CATEGORY

import pandas as pd

from scripts.analysis.statistical_analysis_tests_lib import analyze_all_columns, sort_by_categorical
from sts_sk import paths

df = pd.read_csv(paths.PEARSON_RESULTS, sep=";")
df, _ = sort_by_categorical(df)
all_results, comparison_lines = analyze_all_columns(df)

from sts_sk import paths
from sts_sk.dataset_utils import load_dataset
from sts_sk.final_split import stratified_split

from sts_sk.tree_loader import load_enhanced_tree

import matplotlib.pyplot as plt
import numpy as np


dataset = load_dataset(paths.SICK_SK)

scores = [float(score) for (_,_,score) in dataset]

plt.violinplot(scores)
plt.show()
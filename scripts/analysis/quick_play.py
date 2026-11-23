import matplotlib.pyplot as plt

from sts_sk import paths
from sts_sk.dataset_utils import load_dataset

dataset = load_dataset(paths.SICK_SK)

scores = [float(score) for (_,_,score) in dataset]

plt.violinplot(scores)
plt.show()

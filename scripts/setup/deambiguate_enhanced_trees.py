from json import dumps, loads

from sts_sk import paths

with open(paths.LLM_TREES_DIR / "trees_raw.json", encoding="utf-8-sig") as f:
        print('Found existing trees')
        enhanced_trees = loads(f.read())

enhanced_trees_fixed: dict[str, str] = {}
for key in enhanced_trees:
    key_fixed = ' '.join(sorted(key.split(' ')))
    enhanced_trees_fixed[key_fixed] = enhanced_trees[key]

with open(paths.LLM_TREES_DIR / "trees_raw_deambiguated.json", "w+", encoding="utf-8-sig") as f:
    f.write(dumps(enhanced_trees_fixed, indent=4))

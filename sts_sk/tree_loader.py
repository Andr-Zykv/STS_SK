from json import loads

from . import paths
from .tree import Node
from .typedefs import TreeType

with open(paths.llm_trees_file('basic'), encoding="utf-8-sig") as f:
    loaded_enhanced_trees_basic: dict[str, str] = loads(f.read())

with open(paths.llm_trees_file('subsumer'), encoding="utf-8-sig") as f:
    loaded_enhanced_trees_subsumer: dict[str, str] = loads(f.read())

def extract_taxonomy(raw_response: str) -> list[str]:
    lines = raw_response.split('\n')
    for line in lines:
        if ',' in line:
            return [word.strip().lower() for word in line.split(',')]

    return []

def load_enhanced_tree_edges(root: Node, lemmas_key: str, tree_type: TreeType) -> list[tuple[str, str]]:
    basic_tree_couples = list(root.tree_to_couples())
    new_couples: list[tuple[str, str]] = []
    for raw_couple in basic_tree_couples:
        couple = (raw_couple[0].strip().lower(), raw_couple[1].strip().lower())
        couple_key = '-'.join(couple)

        if couple_key in loaded_enhanced_trees_basic:
            couple_enhancements = extract_taxonomy(loaded_enhanced_trees_basic[couple_key])
            couple_enhancements = [item for item in couple_enhancements if item not in couple]

            extra_couples = list(zip([couple[0], *couple_enhancements[:-1]], [*couple_enhancements[1:], couple[1]], strict=False))
            new_couples = new_couples + extra_couples
        else:
            new_couples.append(couple)

    children = [c[1] for c in new_couples]

    for couple in new_couples:
        if couple[0] != 'root' and couple[0] not in children:
            new_couples.append(('root', couple[0]))
            children.append(couple[0])

    return new_couples

def load_enhanced_tree(root: Node, lemmas_key: str, tree_type: TreeType) -> Node:
    unique_edges = load_enhanced_tree_edges(root, lemmas_key, tree_type)

    nodes = { 'root': Node('root')}
    for edge in unique_edges:
        parent, child = (edge[0], edge[1])
        if parent not in nodes:
            nodes[parent] = Node(parent)

        if child not in nodes:
            nodes[child] = Node(child)

        if nodes[child] not in nodes[parent].children and nodes[parent] not in nodes[child].children and parent != child:
            nodes[parent].add_child(nodes[child])

    decycle_tree_downwards(nodes['root'])

    return nodes['root']

def decycle_tree_downwards(root: Node) -> None:
    root.visited = True
    root.children = [child for child in root.children if not child.visited]
    for child in root.children:
        decycle_tree_downwards(child)

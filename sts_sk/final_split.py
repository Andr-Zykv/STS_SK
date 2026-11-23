from collections.abc import Sequence
from json import dumps, loads
from os import PathLike

from sklearn.model_selection import train_test_split

from . import paths
from .typedefs import DatasetRow


def load_dataset(dataset: str | PathLike[str]) -> list[DatasetRow]:
    data: list[DatasetRow] = []
    with open(dataset,encoding = "utf-8-sig") as file:
        for line in file:
            fields = line.strip().split("\t")
            data.append((fields[1],fields[2],float(fields[0])))
    return data

def count_names(row: DatasetRow) -> int:
    count = 0

    sentence1 = row[0].split()[1:]
    sentence2 = row[1].split()[1:]

    for word in sentence1:
        if word[0].isupper():
            count += 1

    for word in sentence2:
        if word[0].isupper():
            count += 1

    return count

def count_words(row: DatasetRow) -> int:
    return len(row[0].split()) + len(row[1].split())

def get_score_bucket(row: DatasetRow) -> int:
    score = row[2]

    if score < 1:
        return 1

    elif score < 2:
        return 2

    elif score < 3:
        return 3

    elif score < 4:
        return 4

    return 5

def get_name_bucket(row: DatasetRow) -> int:
    names = count_names(row)

    if names == 0:
        return 0

    elif names == 1:
        return 1

    return 2

def get_length_bucket(row: DatasetRow) -> str:
    words = count_words(row)

    if words < 15:
        return "short"

    elif words < 25:
        return "medium"

    return "long"

def stratified_split(dataset: Sequence[DatasetRow]) -> tuple[list[DatasetRow], list[DatasetRow]]:
    train_data: list[DatasetRow]
    test_data: list[DatasetRow]

    try:
        with open(paths.TRAIN_FINAL_SPLIT,encoding='utf-8-sig') as f:
            train_data = [tuple(row) for row in loads(f.read())]
        with open(paths.TEST_FINAL_SPLIT,encoding='utf-8-sig') as f:
            test_data = [tuple(row) for row in loads(f.read())]
    except FileNotFoundError:
        labels: list[str] = []

        for row in dataset:

            label = (
                str(get_score_bucket(row))
                + "_"
                + get_length_bucket(row)
                + "_"
                + str(get_name_bucket(row))
            )

            labels.append(label)

        train_data, test_data = train_test_split(
            dataset,
            test_size=len(dataset) - 1000,
            stratify=labels
        )

        with open(paths.TRAIN_FINAL_SPLIT,'w+',encoding='utf-8-sig') as f:
            f.write(dumps(train_data))
        with open(paths.TEST_FINAL_SPLIT,'w+',encoding='utf-8-sig') as f:
            f.write(dumps(test_data))

    return train_data, test_data


if __name__ == "__main__":
    # Create the final train/test split files if they don't exist yet.
    stratified_split(load_dataset(paths.SICK_SK))

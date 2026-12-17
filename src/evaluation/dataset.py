import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_DATASET_PATH = (
    PROJECT_ROOT / "data" / "evaluation" / "test_dataset.json"
)


def load_evaluation_dataset(dataset_path=None):

    path = Path(dataset_path) if dataset_path else DEFAULT_DATASET_PATH

    if not path.exists():
        raise FileNotFoundError(
            f"Evaluation dataset not found: {path}"
        )

    with open(path, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list):
        raise ValueError("Evaluation dataset must be a JSON list.")

    for index, item in enumerate(dataset):

        required_fields = [
            "question",
            "expected_answer",
            "relevant_sources",
        ]

        for field in required_fields:
            if field not in item:
                raise ValueError(
                    f"Dataset item {index} is missing '{field}'."
                )

    return dataset
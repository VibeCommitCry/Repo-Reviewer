from pathlib import Path

import yaml

from reviewer.retrieval.retrieval_strategy import RetrievalStrategy
from reviewer.retrieval.strategies.no_retrieval import NoRetrievalStrategy
from reviewer.retrieval.strategies.vector_retrieval import VectorRetrievalStrategy

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.yaml"

STRATEGIES: dict[str, type[RetrievalStrategy]] = {
    "vector": VectorRetrievalStrategy,
    "none": NoRetrievalStrategy,
}


def create_strategy(config_path: Path = CONFIG_PATH) -> RetrievalStrategy:
    with open(config_path, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}

    name = config.get("active_strategy", {}).get("retrieval_strategy")
    if name not in STRATEGIES:
        raise ValueError(
            f"Unknown retrieval strategy '{name}'. Choose from: {', '.join(STRATEGIES)}"
        )

    return STRATEGIES[name]()

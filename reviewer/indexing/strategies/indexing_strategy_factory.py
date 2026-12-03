from dataclasses import replace
from pathlib import Path

import yaml

from reviewer.indexing.indexing_strategy import IndexingStrategy
from reviewer.indexing.strategies.langchain_indexing import LangchainIndexingStrategy
from reviewer.models.settings import IndexSettingsBuilder

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.yaml"

STRATEGIES: dict[str, type[IndexingStrategy]] = {
    "langchain": LangchainIndexingStrategy,
}


def create_strategy(slug: str, config_path: Path = CONFIG_PATH) -> IndexingStrategy:
    with open(config_path, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}

    name = config.get("active_strategy", {}).get("indexing_strategy")
    if name not in STRATEGIES:
        raise ValueError(
            f"Unknown indexing strategy '{name}'. Choose from: {', '.join(STRATEGIES)}"
        )

    settings = IndexSettingsBuilder.from_yaml(
        config_path=config_path, strategy=name
    ).build()
    settings = replace(
        settings, collection_prefix=settings.collection_prefix + slug.replace("/", "_")
    )
    return STRATEGIES[name](settings)

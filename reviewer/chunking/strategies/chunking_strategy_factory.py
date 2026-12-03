from pathlib import Path

import yaml

from reviewer.chunking.chunking_strategy import ChunkingStrategy
from reviewer.chunking.strategies.langchain_chunking import LangchainChunkingStrategy
from reviewer.models.settings import ChunkSettingsBuilder

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.yaml"

STRATEGIES: dict[str, type[ChunkingStrategy]] = {
    "langchain": LangchainChunkingStrategy,
}


def create_strategy(config_path: Path = CONFIG_PATH) -> ChunkingStrategy:
    with open(config_path, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}

    name = config.get("active_strategy", {}).get("chunking_strategy")
    if name not in STRATEGIES:
        raise ValueError(
            f"Unknown chunking strategy '{name}'. Choose from: {', '.join(STRATEGIES)}"
        )

    settings = ChunkSettingsBuilder.from_yaml(config_path, name).build()
    return STRATEGIES[name](settings)
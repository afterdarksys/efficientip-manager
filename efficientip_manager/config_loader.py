import yaml
from pathlib import Path
from .schema import EIPConfig
from pydantic import ValidationError
import sys

def load_config(file_path: str) -> EIPConfig:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {file_path}")

    try:
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ValueError(f"Error parsing YAML: {e}")

    try:
        config = EIPConfig(**data)
        return config
    except ValidationError as e:
        raise ValueError(f"Configuration validation failed: {e}")

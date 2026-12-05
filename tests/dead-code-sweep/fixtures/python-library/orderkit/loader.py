import importlib
from pathlib import Path

DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "config" / "plugins.yaml"


def load_exporter(config_path: Path = DEFAULT_CONFIG):
    """Build the exporter named by the `exporter:` line, written as `module:Class`."""
    for line in config_path.read_text().splitlines():
        key, _, value = line.partition(":")
        if key.strip() == "exporter":
            module_name, _, class_name = value.strip().partition(":")
            module = importlib.import_module(module_name)
            return getattr(module, class_name)()
    raise LookupError("no exporter configured")

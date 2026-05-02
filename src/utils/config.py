"""
Configuration management (robust version)
"""

import yaml
from pathlib import Path
from typing import Any, Dict
from loguru import logger


class ConfigManager:
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = Path(config_path)

        # Ensure config folder exists
        self.config_path.parent.mkdir(parents=True, exist_ok=True)

        self.config = self._load_config()

    # -----------------------------
    # LOAD CONFIG
    # -----------------------------
    def _load_config(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            logger.warning(f"⚠ Config not found: {self.config_path}")
            config = self._get_default_config()
            self._save_config(config)   # auto-create file
            return config

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f) or {}

            # merge with defaults (important)
            return self._merge_with_default(config)

        except Exception as e:
            logger.error(f"❌ Failed to load config: {e}")
            return self._get_default_config()

    # -----------------------------
    # DEFAULT CONFIG
    # -----------------------------
    def _get_default_config(self) -> Dict[str, Any]:
        return {
            "model": {
                "name": "Qwen/Qwen2-0.5B",   # ✅ lighter for your CPU
                "freeze_layers": 2,
                "lora_r": 8,
                "lora_alpha": 32,
                "lora_dropout": 0.1
            },
            "training": {
                "output_dir": "models/fine_tuned/courage_bot",
                "epochs": 3,
                "batch_size": 1,
                "gradient_accumulation": 4,
                "learning_rate": 2e-4
            },
            "data": {
                "book_path": "data/raw/courage_is_calling.txt"
            },
            "responsible_ai": {
                "enabled": True
            }
        }

    # -----------------------------
    # MERGE DEFAULT + USER CONFIG
    # -----------------------------
    def _merge_with_default(self, user_config: Dict) -> Dict:
        default = self._get_default_config()

        def merge(d, u):
            for k, v in u.items():
                if isinstance(v, dict) and k in d:
                    d[k] = merge(d.get(k, {}), v)
                else:
                    d[k] = v
            return d

        return merge(default, user_config)

    # -----------------------------
    # SAVE CONFIG
    # -----------------------------
    def _save_config(self, config: Dict):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                yaml.dump(config, f, sort_keys=False)
            logger.info(f"💾 Config saved: {self.config_path}")
        except Exception as e:
            logger.error(f"❌ Failed to save config: {e}")

    # -----------------------------
    # GET VALUE
    # -----------------------------
    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split(".")
        value = self.config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    # -----------------------------
    # SET VALUE (NEW FEATURE)
    # -----------------------------
    def set(self, key: str, value: Any):
        keys = key.split(".")
        config = self.config

        for k in keys[:-1]:
            config = config.setdefault(k, {})

        config[keys[-1]] = value
        self._save_config(self.config)

    # -----------------------------
    # GET FULL CONFIG
    # -----------------------------
    def all(self) -> Dict[str, Any]:
        return self.config
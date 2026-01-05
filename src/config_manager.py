import json
import os
from typing import Dict, Any


class ConfigManager:
    """Manages application configuration from JSON file."""

    def __init__(self, config_path: str = None):
        """
        Initialize the config manager.

        Args:
            config_path: Path to the config.json file. Defaults to config/config.json
        """
        if config_path is None:
            # Get the project root directory (parent of src)
            current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            config_path = os.path.join(current_dir, 'config', 'config.json')

        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Config file not found at {self.config_path}. "
                "Please copy config.json.example to config.json and fill in your credentials."
            )
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in config file: {e}")

    def get(self, *keys: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.

        Args:
            *keys: Keys to traverse (e.g., 'notion', 'integration_secret')
            default: Default value if key not found

        Returns:
            The configuration value or default

        Example:
            config.get('notion', 'integration_secret')
        """
        value = self.config
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
                if value is None:
                    return default
            else:
                return default
        return value

    def get_notion_secret(self) -> str:
        """Get the Notion integration secret."""
        secret = self.get('notion', 'integration_secret')
        if not secret or secret == "YOUR_NOTION_INTEGRATION_SECRET_HERE":
            raise ValueError("Notion integration secret not configured in config.json")
        return secret

    def get_discord_webhook(self) -> str:
        """Get the Discord webhook URL."""
        webhook = self.get('discord', 'webhook_url')
        if not webhook or webhook == "YOUR_DISCORD_WEBHOOK_URL_HERE":
            raise ValueError("Discord webhook URL not configured in config.json")
        return webhook

    def get_polling_config(self) -> Dict[str, Any]:
        """Get the polling configuration."""
        return {
            'interval_seconds': self.get('polling', 'interval_seconds', default=60),
            'enabled': self.get('polling', 'enabled', default=True),
            'monitor_comments': self.get('polling', 'monitor_comments', default=True),
            'monitor_properties': self.get('polling', 'monitor_properties', default=True),
            'monitor_content': self.get('polling', 'monitor_content', default=True),
            'target_databases': self.get('polling', 'target_databases', default=[])
        }

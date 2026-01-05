# Notion Relay

A Python application for reading data from Notion and relaying notifications to other services like Discord.

## Features

- Read data from Notion databases and pages
- Send notifications to Discord via webhooks
- Modular architecture with separate service classes
- Easy configuration via JSON file
- Track detailed information from Notion workspace

## Project Structure

```
notion-relay/
├── config/
│   └── config.json.example    # Configuration template
├── src/
│   ├── __init__.py            # Package initializer
│   ├── config_manager.py      # Configuration management
│   ├── notion_service.py      # Notion API interactions
│   └── discord_service.py     # Discord webhook notifications
├── main.py                    # Main entry point
├── requirements.txt           # Python dependencies
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## Setup

### 1. Create a Virtual Environment (Recommended)

```bash
cd C:\Users\User\PycharmProjects\PythonProject\notion-relay
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Notion Integration

1. Go to [Notion Integrations](https://www.notion.so/my-integrations)
2. Click "New integration"
3. Give it a name (e.g., "Notion Relay")
4. Copy the "Internal Integration Secret"

### 4. Configure Discord Webhook

1. Go to your Discord server settings
2. Navigate to Integrations > Webhooks
3. Create a new webhook
4. Copy the webhook URL

### 5. Create Configuration File

```bash
# Copy the example config
copy config\config.json.example config\config.json
```

Then edit `config/config.json` with your credentials:

```json
{
  "notion": {
    "integration_secret": "secret_xxxxxxxxxxxxxxxxxxxxx"
  },
  "discord": {
    "webhook_url": "https://discord.com/api/webhooks/xxxxx/xxxxx"
  }
}
```

### 6. Share Notion Pages with Integration

In Notion, click "Share" on any page or database you want to access, and invite your integration.

## Usage

Run the main script:

```bash
python main.py
```

## Services Documentation

### NotionService

Methods for interacting with Notion:
- `get_database(database_id)` - Retrieve a database
- `query_database(database_id, filter_params)` - Query database with filters
- `get_page(page_id)` - Retrieve a page
- `search(query)` - Search for pages and databases
- `list_users()` - List workspace users

### DiscordService

Methods for Discord notifications:
- `send_message(content, username)` - Send simple text message
- `send_embed(title, description, color, fields, url)` - Send rich embed
- `send_notion_update(page_title, page_url, properties)` - Send Notion update notification

### ConfigManager

Methods for configuration:
- `get(*keys, default)` - Get config value using keys
- `get_notion_secret()` - Get Notion integration secret
- `get_discord_webhook()` - Get Discord webhook URL

## Example Usage

```python
from src.config_manager import ConfigManager
from src.notion_service import NotionService
from src.discord_service import DiscordService

# Initialize
config = ConfigManager()
notion = NotionService(config.get_notion_secret())
discord = DiscordService(config.get_discord_webhook())

# Query a database
results = notion.query_database("your_database_id")

# Send notification
discord.send_embed(
    title="Database Updated",
    description=f"Found {len(results)} items",
    color=0x5865F2
)
```

## Future Enhancements

- Create, update, and delete Notion pages
- Support for multiple Discord webhooks
- Scheduled notifications
- Database change monitoring
- More notification service integrations

## License

This project is for personal use and learning.

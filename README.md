# Notion Relay

A Python application that monitors Notion databases for changes and sends real-time notifications to Discord. Perfect for tracking task status changes, new comments, and property updates in your Notion workspace.

## Features

- **Real-time Change Detection**: Monitors Notion databases every 60 seconds
- **Status Change Notifications**: Get notified when task status changes (Done → In Progress, etc.)
- **Property Update Tracking**: Monitor changes to properties like Priority, Assignee, Due Date, etc.
- **Comment Notifications**: Be alerted when new comments are added
- **Discord Integration**: Rich embed notifications with direct links to changed pages
- **Targeted Monitoring**: Configure specific databases to monitor
- **Persistent State**: Tracks what's been seen to avoid duplicate notifications

## Project Structure

```
notion-relay/
├── config/
│   ├── config.json              # Your configuration (not in git)
│   └── config.json.example      # Configuration template
├── src/
│   ├── __init__.py
│   ├── config_manager.py        # Configuration management
│   ├── notion_service.py        # Notion API interactions
│   ├── discord_service.py       # Discord webhook notifications
│   ├── state_manager.py         # Change tracking state
│   ├── change_detector.py       # Detect page changes
│   └── notification_formatter.py # Format Discord messages
├── state/
│   └── state.json               # Tracking state (auto-generated)
├── poller.py                    # Main application (runs continuously)
├── test_single_poll.py          # Test a single poll iteration
├── test_notifications.py        # Test Discord notifications
├── diagnose_access.py           # Diagnose Notion access issues
├── requirements.txt             # Python dependencies
├── .gitignore
└── README.md
```

## Quick Start

### 1. Prerequisites

- Python 3.7+
- A Notion account (free tier works!)
- A Discord server with webhook permissions

### 2. Installation

```bash
# Clone or download the repository
cd notion-relay

# Create virtual environment (recommended)
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Set Up Notion Integration

1. Go to [Notion Integrations](https://www.notion.so/my-integrations)
2. Click **"+ New integration"**
3. Give it a name (e.g., "TaskTrack Monitor")
4. Select your workspace
5. Click **"Submit"**
6. Copy the **"Internal Integration Secret"** (starts with `ntn_`)

### 4. Share Database with Integration

1. Open your Notion workspace
2. Navigate to the database you want to monitor (e.g., APP_TaskTracks)
3. Click the **"..."** menu at the top right
4. Click **"Connections"** or **"Add connections"**
5. Search for your integration name
6. Click to add it

**Important**: The integration can only see pages/databases you explicitly share with it!

### 5. Set Up Discord Webhook

1. Open your Discord server
2. Go to **Server Settings** → **Integrations** → **Webhooks**
3. Click **"New Webhook"**
4. Choose a channel for notifications
5. Copy the **Webhook URL**

### 6. Configure the Application

```bash
# Copy the example configuration
cp config/config.json.example config/config.json

# Edit config/config.json with your credentials
```

**config/config.json:**
```json
{
  "notion": {
    "integration_secret": "ntn_YOUR_SECRET_HERE"
  },
  "discord": {
    "webhook_url": "https://discord.com/api/webhooks/YOUR_WEBHOOK_URL"
  },
  "polling": {
    "interval_seconds": 60,
    "enabled": true,
    "monitor_comments": true,
    "monitor_properties": true,
    "monitor_content": false,
    "target_databases": [
      {
        "id": "YOUR_DATABASE_ID_HERE",
        "name": "APP_TaskTracks",
        "is_data_source": false
      }
    ]
  }
}
```

### 7. Find Your Database ID

Run the diagnostic tool to find your database:

```bash
python diagnose_access.py
```

This will show all accessible databases and their IDs. Copy the ID of the database you want to monitor and add it to `config.json` under `target_databases`.

### 8. Test the Setup

```bash
# Test Discord notifications
python test_notifications.py

# Test a single poll
python test_single_poll.py
```

### 9. Start Monitoring

```bash
python poller.py
```

The poller will:
- Query your configured database(s) every 60 seconds
- Detect any changes to status, properties, or comments
- Send Discord notifications with page titles and links
- Run continuously until you press Ctrl+C

## Configuration Options

### Polling Settings

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `interval_seconds` | integer | 60 | Seconds between each poll |
| `enabled` | boolean | true | Enable/disable polling |
| `monitor_comments` | boolean | true | Notify on new comments |
| `monitor_properties` | boolean | true | Notify on property changes |
| `monitor_content` | boolean | false | Notify on content edits (not recommended for databases) |

### Target Databases

You can monitor multiple databases by adding them to the `target_databases` array:

```json
"target_databases": [
  {
    "id": "database-id-1",
    "name": "Project Tasks",
    "is_data_source": false
  },
  {
    "id": "database-id-2",
    "name": "Sprint Board",
    "is_data_source": false
  }
]
```

**Finding Database IDs:**
- Run `python diagnose_access.py`
- Or check the Notion page URL: `https://notion.so/workspace/DATABASE_ID?v=...`

**is_data_source:** Set to `false` for inline databases (most common). Set to `true` only if you have a standalone database object.

## Usage Examples

### Monitor Task Status Changes

1. Configure `monitor_properties: true`
2. Start the poller: `python poller.py`
3. Change a task status in Notion (e.g., "To Do" → "In Progress")
4. Within 60 seconds, receive a Discord notification showing:
   - Task name
   - Current status
   - All properties
   - Link to the page

### Monitor New Comments

1. Configure `monitor_comments: true`
2. Start the poller
3. Add a comment to any page in the monitored database
4. Receive notification with:
   - Comment text
   - Comment author
   - Link to the page

### Multiple Databases

Monitor different databases with different settings by running multiple poller instances with different config files:

```bash
# Terminal 1: Monitor project tasks
python poller.py

# Terminal 2: Monitor with different config
python poller.py --config config/config-sprint.json  # (if you implement this option)
```

## Troubleshooting

### No Changes Detected

**Problem:** Poller runs but doesn't detect changes

**Solutions:**
1. Check that the database is shared with your integration
2. Verify the database ID in config.json is correct
3. Run `python find_pending_page.py` to see if changes are detected
4. Make sure you're editing pages AFTER the poller starts

### "No pages found"

**Problem:** Database query returns 0 pages

**Solutions:**
1. Make sure you shared the database with the integration (not just the parent page)
2. Run `python diagnose_access.py` to check access
3. Try sharing the parent page AND the database
4. Check that the database ID is correct

### "Untitled" in Notifications

**Problem:** Page titles show as "Untitled"

**Solution:** This has been fixed! The poller now correctly extracts titles from database pages. If you still see this:
1. Pull the latest code
2. Restart the poller
3. The title property "Task name" is now supported

### Status Changes Not Detected

**Problem:** Changed status but no notification

**Solutions:**
1. Wait up to 60 seconds for the next poll
2. Check that `monitor_properties: true` in config
3. Run `python debug_status_change.py` to verify change detection
4. Make sure the stored state hasn't already recorded the new status

### Discord Webhook Errors

**Problem:** Notifications fail to send

**Solutions:**
1. Verify webhook URL in config.json
2. Test with: `python test_notifications.py`
3. Check that the webhook wasn't deleted in Discord
4. Ensure the Discord channel still exists

## Utilities & Testing

### Diagnostic Tools

```bash
# Check Notion access and find databases
python diagnose_access.py

# Find pages with specific status
python find_pending_page.py

# Debug status change detection
python debug_status_change.py

# Inspect page structure and properties
python inspect_page_structure.py
```

### Testing Tools

```bash
# Test Discord notifications
python test_notifications.py

# Test a single poll iteration
python test_single_poll.py

# Test database access
python test_database_query.py
```

## API Reference

### NotionService

```python
# Query a database
pages = notion_service.query_database(database_id, is_data_source=False)

# Get page details
page = notion_service.get_page(page_id)

# Extract page title
title = notion_service.extract_page_title(page)

# Get page comments
comments = notion_service.get_page_comments(page_id)

# Create property snapshot (for change detection)
hash = notion_service.extract_properties_snapshot(page)
```

### DiscordService

```python
# Send simple message
discord_service.send_message(content="Hello!", username="Bot")

# Send rich embed
discord_service.send_embed(
    title="Status Update",
    description="Task completed",
    url="https://notion.so/...",
    fields=[
        {"name": "Status", "value": "Done", "inline": True},
        {"name": "Assignee", "value": "John", "inline": True}
    ],
    color=0x00FF00  # Green
)

# Send property change notification
discord_service.send_property_update_notification(
    page_title="Task Name",
    page_url="https://...",
    changed_properties={"Status": "Done", "Priority": "High"},
    author_name="John Doe"
)
```

### StateManager

```python
# Get stored state for a page
state = state_manager.get_page_state(page_id)

# Update page state
state_manager.update_page_state(
    page_id=page_id,
    last_edited="2025-01-05T12:00:00Z",
    props_hash="abc123...",
    comment_ids=["comment1", "comment2"],
    title="Page Title",
    url="https://..."
)

# Save state to disk
state_manager.save_state()
```

## How It Works

1. **Polling Loop**: Every 60 seconds, the poller queries your configured database(s)
2. **State Comparison**: For each page, it compares current state with stored state:
   - Property hash (detects any property changes)
   - Comment IDs list (detects new comments)
   - Last edited time (detects content changes)
3. **Change Detection**: If differences are found, creates a Change object
4. **Notification**: Formats and sends Discord notification with:
   - Page title (properly extracted from "Task name" property)
   - Direct link to the page
   - Change details (status, properties, comments)
   - Author who made the change
5. **State Update**: Stores new state to avoid duplicate notifications

## Development

### Project Dependencies

- **notion-client**: Official Notion SDK for Python
- **requests**: HTTP library for Discord webhooks
- **httpx**: Alternative HTTP client (used for database queries)

### Adding New Features

1. **New property types**: Edit `notion_service.py` → `extract_properties_snapshot()`
2. **Custom notifications**: Edit `notification_formatter.py`
3. **New monitoring modes**: Edit `change_detector.py`

## Security Notes

- Never commit `config/config.json` (it's in .gitignore)
- Never share your Notion integration secret
- Never share your Discord webhook URL
- Keep `state/state.json` private (contains page IDs)

## Performance

- **API Calls per poll**: ~2-3 calls (1 database query + 1-2 detail fetches)
- **Notion Rate Limit**: 3 requests/second (we're well below this)
- **Memory Usage**: ~20-50MB (stores state for all monitored pages)
- **Recommended interval**: 60 seconds (balances freshness vs. API usage)

## Limitations

- **Notion Free Tier**: No webhooks available, polling is required
- **Inline Databases**: Only detects changes to pages inside databases, not to database structure
- **Comment Permissions**: Requires comment read permissions on integration
- **Content Monitoring**: Not recommended for databases (use property monitoring instead)

## Roadmap

- [ ] Web UI for configuration
- [ ] Multiple notification channels (Slack, Teams, Email)
- [ ] Custom notification templates
- [ ] Filtering rules (only notify for specific status changes)
- [ ] Aggregated daily summary notifications
- [ ] Database schema change detection

## Contributing

This is a personal project, but suggestions and improvements are welcome!

## License

MIT License - feel free to use and modify for your needs.

## Support

If you encounter issues:
1. Check the Troubleshooting section
2. Run diagnostic tools (`diagnose_access.py`, `debug_status_change.py`)
3. Check logs for error messages
4. Verify your configuration matches the examples

---

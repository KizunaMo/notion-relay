"""
Notion Relay - Polling Monitor

Background script that polls Notion for changes and sends Discord notifications.
"""

import time
import sys
from datetime import datetime

from src.config_manager import ConfigManager
from src.notion_service import NotionService
from src.discord_service import DiscordService
from src.state_manager import StateManager
from src.change_detector import ChangeDetector
from src.notification_formatter import NotificationFormatter


# Global service instances
config_manager = None
notion_service = None
discord_service = None
state_manager = None
change_detector = None
notification_formatter = None
polling_config = None


def initialize_services():
    """Initialize all service instances."""
    global config_manager, notion_service, discord_service, state_manager
    global change_detector, notification_formatter, polling_config

    print("Initializing services...")

    # Load configuration
    config_manager = ConfigManager()

    # Get polling config
    polling_config = config_manager.get_polling_config()

    # Initialize services
    notion_service = NotionService(config_manager.get_notion_secret())
    discord_service = DiscordService(config_manager.get_discord_webhook())
    state_manager = StateManager()
    change_detector = ChangeDetector(notion_service)
    notification_formatter = NotificationFormatter(notion_service, discord_service)

    print("Services initialized successfully")


def poll_once():
    """
    Execute a single poll iteration.

    Returns:
        True if polling was successful
    """
    try:
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Polling Notion for changes...")

        all_pages = []

        # Check if we have target databases configured
        target_databases = polling_config.get('target_databases', [])

        if target_databases:
            # Only monitor specific databases
            print(f"Monitoring {len(target_databases)} target database(s):")

            for db_config in target_databases:
                db_id = db_config.get('id')
                db_name = db_config.get('name', 'Unknown')
                is_data_source = db_config.get('is_data_source', False)

                try:
                    print(f"  Querying database '{db_name}' (ID: {db_id})...")
                    db_pages = notion_service.query_database(db_id, is_data_source=is_data_source)
                    print(f"    Found {len(db_pages)} pages")
                    all_pages.extend(db_pages)
                except Exception as e:
                    print(f"    ERROR: {e}")
                    continue

        else:
            # Original behavior - search all pages and databases
            print("No target databases configured - monitoring all accessible pages")

            # Get recent pages from Notion search
            pages = notion_service.search_recent_pages()
            print(f"Found {len(pages)} pages from search")

            # Also get pages from databases
            all_results = notion_service.search("")
            databases = []

            # Find all accessible databases
            for item in all_results:
                obj_type = item.get('object')
                if obj_type == 'database' or obj_type == 'data_source':
                    databases.append(item)

            # Query each database to get pages inside
            database_pages = []
            for db in databases:
                try:
                    db_id = db.get('id')
                    db_type = db.get('object')
                    db_title = notion_service.extract_page_title(db)
                    is_data_source = (db_type == 'data_source')
                    db_pages = notion_service.query_database(db_id, is_data_source=is_data_source)
                    print(f"  Found {len(db_pages)} pages in database '{db_title}' (type: {db_type})")
                    database_pages.extend(db_pages)
                except Exception as e:
                    # Skip databases that can't be queried
                    if "Insufficient permissions" not in str(e):
                        print(f"  Warning: Could not query database '{db_title}': {e}")
                    continue

            # Combine
            all_pages = pages + database_pages

        print(f"Total pages to monitor: {len(all_pages)}")

        # Track changes detected
        changes_detected = 0

        # Check each page for changes
        for page in all_pages:
            try:
                # Validate page object
                if not page or not isinstance(page, dict):
                    continue

                page_id = page.get("id")
                if not page_id:
                    continue

                page_title = notion_service.extract_page_title(page)

                # Get current state
                current_last_edited = page.get("last_edited_time", "")

                try:
                    current_props_hash = notion_service.extract_properties_snapshot(page)
                except Exception as e:
                    print(f"  Warning: Could not hash properties for '{page_title}': {e}")
                    current_props_hash = ""

                # Get current comments if monitoring is enabled
                current_comment_ids = []
                if polling_config.get('monitor_comments'):
                    try:
                        comments = notion_service.get_page_comments(page_id)
                        current_comment_ids = [c.get("id") for c in comments if c]
                    except Exception as e:
                        # Silently skip permission errors
                        if "Insufficient permissions" not in str(e):
                            print(f"  Warning: Could not fetch comments for '{page_title}': {e}")

                # Get stored state
                stored_state = state_manager.get_page_state(page_id)

                # Detect changes
                changes = change_detector.detect_changes(page, stored_state, current_comment_ids)

                # Filter changes based on monitoring config
                filtered_changes = []
                for change in changes:
                    if change.type == 'comment' and polling_config.get('monitor_comments'):
                        filtered_changes.append(change)
                    elif change.type == 'property' and polling_config.get('monitor_properties'):
                        filtered_changes.append(change)
                    elif change.type == 'content' and polling_config.get('monitor_content'):
                        filtered_changes.append(change)

                # Send notifications for changes
                for change in filtered_changes:
                    print(f"  Detected {change.type} change in '{page_title}'")
                    if notification_formatter.send_change_notification(change):
                        print(f"  ✓ Notification sent for {change.type} change")
                        changes_detected += 1
                    else:
                        print(f"  ✗ Failed to send notification for {change.type} change")

                # Update stored state
                page_url = notion_service.extract_page_url(page)
                state_manager.update_page_state(
                    page_id=page_id,
                    last_edited=current_last_edited,
                    props_hash=current_props_hash,
                    comment_ids=current_comment_ids,
                    title=page_title,
                    url=page_url
                )

            except Exception as e:
                print(f"  Error processing page '{page_title}': {e}")
                continue

        # Update last poll time
        state_manager.set_last_poll_time(datetime.now().isoformat())
        state_manager.save_state()

        if changes_detected > 0:
            print(f"Poll complete - {changes_detected} change(s) detected and notified")
        else:
            print("Poll complete - No changes detected")

        return True

    except Exception as e:
        print(f"Error during polling: {e}")
        # Try to notify Discord of error
        try:
            discord_service.send_message(
                content=f"⚠️ Polling error: {str(e)}",
                username="Notion Relay Monitor"
            )
        except Exception:
            pass
        return False


def display_startup_info():
    """Display startup information."""
    print("\n" + "=" * 70)
    print("NOTION RELAY - POLLING MONITOR")
    print("=" * 70)
    print(f"\nMonitoring Configuration:")
    print(f"  Polling interval: {polling_config.get('interval_seconds')} seconds")
    print(f"  Monitor comments: {polling_config.get('monitor_comments')}")
    print(f"  Monitor properties: {polling_config.get('monitor_properties')}")
    print(f"  Monitor content: {polling_config.get('monitor_content')}")
    print(f"\nState file: {state_manager.state_path}")

    last_poll = state_manager.get_last_poll_time()
    if last_poll:
        print(f"Last poll: {last_poll}")
    else:
        print("Last poll: Never (first run)")

    tracked_pages = len(state_manager.get_all_tracked_pages())
    print(f"Tracked pages: {tracked_pages}")

    print("\nPress Ctrl+C to stop monitoring")
    print("=" * 70 + "\n")


def main():
    """Main entry point for polling monitor."""
    print("Notion Relay Polling Monitor - Starting...")

    try:
        # Initialize services
        initialize_services()

        # Check if polling is enabled
        if not polling_config.get('enabled'):
            print("Polling is disabled in configuration. Exiting.")
            sys.exit(0)

        # Display startup info
        display_startup_info()

        # Send startup notification
        try:
            discord_service.send_message(
                content="✅ Notion Relay Monitor started - Now monitoring for changes",
                username="Notion Relay Monitor"
            )
        except Exception:
            pass

        # Main polling loop
        interval = polling_config.get('interval_seconds', 60)

        while True:
            # Execute poll
            poll_once()

            # Wait for next poll
            print(f"Waiting {interval} seconds until next poll...")
            time.sleep(interval)

    except KeyboardInterrupt:
        print("\n\nShutdown requested - Saving state...")
        try:
            state_manager.save_state()
            discord_service.send_message(
                content="🛑 Notion Relay Monitor stopped",
                username="Notion Relay Monitor"
            )
        except Exception:
            pass
        print("Goodbye!")
        sys.exit(0)

    except Exception as e:
        print(f"\nFatal error: {e}")
        try:
            discord_service.send_message(
                content=f"❌ Notion Relay Monitor crashed: {str(e)}",
                username="Notion Relay Monitor"
            )
        except Exception:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()

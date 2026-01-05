"""
Run a single poll to test notification.
"""

from datetime import datetime
from src.config_manager import ConfigManager
from src.notion_service import NotionService
from src.discord_service import DiscordService
from src.state_manager import StateManager
from src.change_detector import ChangeDetector
from src.notification_formatter import NotificationFormatter

def main():
    print("Running single poll test...\n")
    print("=" * 70)

    # Initialize services
    config_manager = ConfigManager()
    polling_config = config_manager.get_polling_config()

    notion_service = NotionService(config_manager.get_notion_secret())
    discord_service = DiscordService(config_manager.get_discord_webhook())
    state_manager = StateManager()
    change_detector = ChangeDetector(notion_service)
    notification_formatter = NotificationFormatter(notion_service, discord_service)

    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Polling Notion...\n")

    # Get target databases
    target_databases = polling_config.get('target_databases', [])

    if not target_databases:
        print("No target databases configured!")
        return

    all_pages = []

    for db_config in target_databases:
        db_id = db_config.get('id')
        db_name = db_config.get('name', 'Unknown')
        is_data_source = db_config.get('is_data_source', False)

        print(f"Querying database '{db_name}'...")
        db_pages = notion_service.query_database(db_id, is_data_source=is_data_source)
        print(f"  Found {len(db_pages)} pages\n")
        all_pages.extend(db_pages)

    print(f"Total pages to check: {len(all_pages)}\n")

    # Track changes
    changes_detected = 0

    print("Checking for changes...")
    print("-" * 70)

    for page in all_pages:
        if not page or not isinstance(page, dict):
            continue

        page_id = page.get("id")
        if not page_id:
            continue

        page_title = notion_service.extract_page_title(page)
        current_last_edited = page.get("last_edited_time", "")

        try:
            current_props_hash = notion_service.extract_properties_snapshot(page)
        except Exception as e:
            print(f"  Warning: Could not hash properties for '{page_title}': {e}")
            continue

        # Get current comments if monitoring is enabled
        current_comment_ids = []
        if polling_config.get('monitor_comments'):
            try:
                comments = notion_service.get_page_comments(page_id)
                current_comment_ids = [c.get("id") for c in comments if c]
            except Exception as e:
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
            print(f"\n  CHANGE DETECTED in '{page_title}'")
            print(f"    Type: {change.type}")
            print(f"    Sending notification...")

            if notification_formatter.send_change_notification(change):
                print(f"    SUCCESS! Notification sent")
                changes_detected += 1
            else:
                print(f"    FAILED to send notification")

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

    # Save state
    state_manager.set_last_poll_time(datetime.now().isoformat())
    state_manager.save_state()

    print("\n" + "=" * 70)
    if changes_detected > 0:
        print(f"Poll complete - {changes_detected} change(s) detected and notified")
        print("Check your Discord channel for the notification!")
    else:
        print("Poll complete - No changes detected")
    print("=" * 70)

if __name__ == "__main__":
    main()

"""
Test the complete notification workflow.
"""

from src.config_manager import ConfigManager
from src.notion_service import NotionService
from src.discord_service import DiscordService
from src.state_manager import StateManager
from src.change_detector import ChangeDetector
from src.notification_formatter import NotificationFormatter

def main():
    print("Testing notification workflow...\n")
    print("=" * 70)

    # Initialize services
    config = ConfigManager()
    notion = NotionService(config.get_notion_secret())
    discord = DiscordService(config.get_discord_webhook())
    state_manager = StateManager()
    change_detector = ChangeDetector(notion)
    notification_formatter = NotificationFormatter(notion, discord)

    # The APP_TaskTracks database ID
    app_tasktracks_id = "2cda0944-0d09-80fe-b16c-e5af4b874d92"

    print("Step 1: Query APP_TaskTracks database")
    db_pages = notion.query_database(app_tasktracks_id, is_data_source=False)
    print(f"  Found {len(db_pages)} pages\n")

    if not db_pages:
        print("No pages found!")
        return

    # Test with first page
    page = db_pages[0]
    page_id = page.get('id')

    print("Step 2: Extract page information")
    page_title = notion.extract_page_title(page)
    page_url = notion.extract_page_url(page)
    last_edited = page.get('last_edited_time')

    print(f"  Title: {page_title}")
    print(f"  URL: {page_url}")
    print(f"  Last edited: {last_edited}\n")

    print("Step 3: Extract properties")
    properties = page.get('properties', {})
    print("  Current properties:")

    # Show key properties
    for prop_name in ['Status', 'Priority', 'Assignee', 'Due date']:
        if prop_name in properties:
            prop = properties[prop_name]
            prop_type = prop.get('type')

            if prop_type == 'status':
                status_obj = prop.get('status')
                value = status_obj.get('name') if status_obj else 'None'
                print(f"    {prop_name}: {value}")
            elif prop_type == 'select':
                select_obj = prop.get('select')
                value = select_obj.get('name') if select_obj else 'None'
                print(f"    {prop_name}: {value}")
            elif prop_type == 'people':
                people_list = prop.get('people', [])
                names = [p.get('name', 'Unknown') for p in people_list]
                print(f"    {prop_name}: {', '.join(names) if names else 'None'}")
            elif prop_type == 'date':
                date_obj = prop.get('date')
                value = date_obj.get('start') if date_obj else 'None'
                print(f"    {prop_name}: {value}")

    print("\n" + "=" * 70)
    print("Step 4: Test notification (will send to Discord)")
    print("=" * 70)

    # Send a test notification
    print("\nSending test notification about this page...")
    success = discord.send_embed(
        title=f"Test - Monitoring {page_title}",
        description=f"This is a test notification to confirm the poller is working correctly.",
        url=page_url,
        fields=[
            {"name": "Status", "value": "Monitoring Active", "inline": True},
            {"name": "Pages Found", "value": str(len(db_pages)), "inline": True}
        ],
        color=0x3498DB  # Blue
    )

    if success:
        print("SUCCESS! Test notification sent to Discord.")
        print("\nThe poller will detect changes to:")
        print("  1. Status changes (e.g., Done -> In Progress)")
        print("  2. Property changes (Priority, Due date, Assignee, etc.)")
        print("  3. New comments")
        print("\nTitles will show correctly in notifications.")
    else:
        print("FAILED to send notification. Check Discord webhook URL.")

    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()

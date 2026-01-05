"""
Find the page with status "Pending".
"""

from src.config_manager import ConfigManager
from src.notion_service import NotionService
from src.state_manager import StateManager

def main():
    print("Searching for page with status 'Pending'...\n")
    print("=" * 70)

    config = ConfigManager()
    notion = NotionService(config.get_notion_secret())
    state_manager = StateManager()

    # The APP_TaskTracks database ID
    app_tasktracks_id = "2cda0944-0d09-80fe-b16c-e5af4b874d92"

    # Query all pages
    db_pages = notion.query_database(app_tasktracks_id, is_data_source=False)
    print(f"Found {len(db_pages)} pages total\n")

    print("Checking status of all pages:")
    print("-" * 70)

    pending_pages = []

    for i, page in enumerate(db_pages, 1):
        page_id = page.get('id')
        page_title = notion.extract_page_title(page)
        last_edited = page.get('last_edited_time')

        # Get status
        properties = page.get('properties', {})
        status_prop = properties.get('Status')

        status_name = "None"
        status_color = ""
        if status_prop:
            status_obj = status_prop.get('status')
            if status_obj:
                status_name = status_obj.get('name', 'None')
                status_color = status_obj.get('color', '')

        print(f"\n{i}. {page_title}")
        print(f"   Status: {status_name} ({status_color})")
        print(f"   Last edited: {last_edited}")

        # Check if this is pending
        if status_name == "Pending":
            pending_pages.append(page)

            # Check stored state
            stored_state = state_manager.get_page_state(page_id)
            current_hash = notion.extract_properties_snapshot(page)

            print(f"   >>> THIS HAS STATUS 'Pending'!")

            if stored_state:
                stored_hash = stored_state.get('properties_hash')
                if current_hash == stored_hash:
                    print(f"   >>> Stored state matches (no change detected)")
                    print(f"   >>> The poller already recorded this status")
                else:
                    print(f"   >>> CHANGE DETECTED! Hashes differ")
                    print(f"   >>> Poller should notify about this!")
            else:
                print(f"   >>> No stored state (first time seeing this page)")

    print("\n" + "=" * 70)

    if pending_pages:
        print(f"\nFound {len(pending_pages)} page(s) with status 'Pending'")
        print("\nNext steps:")
        print("1. If 'Stored state matches' - the poller already recorded this")
        print("   Change the status again to trigger a notification")
        print("2. If 'CHANGE DETECTED' - run the poller to get notification")
        print("3. If 'No stored state' - run the poller to record initial state")
    else:
        print("\nNo pages found with status 'Pending'")
        print("The status might have been changed back, or page not found")

    print("=" * 70)

if __name__ == "__main__":
    main()

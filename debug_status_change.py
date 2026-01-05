"""
Debug status change detection.
"""

from src.config_manager import ConfigManager
from src.notion_service import NotionService
from src.state_manager import StateManager
import json

def main():
    print("Debugging status change detection...\n")
    print("=" * 70)

    config = ConfigManager()
    notion = NotionService(config.get_notion_secret())
    state_manager = StateManager()

    # The APP_TaskTracks database ID
    app_tasktracks_id = "2cda0944-0d09-80fe-b16c-e5af4b874d92"

    print("Step 1: Query current pages")
    db_pages = notion.query_database(app_tasktracks_id, is_data_source=False)
    print(f"  Found {len(db_pages)} pages\n")

    # Check first page
    page = db_pages[0]
    page_id = page.get('id')
    page_title = notion.extract_page_title(page)

    print(f"Step 2: Checking page '{page_title}'")
    print(f"  ID: {page_id}\n")

    # Get current status
    properties = page.get('properties', {})
    status_prop = properties.get('Status')

    if status_prop:
        status_obj = status_prop.get('status')
        if status_obj:
            print(f"  Current status in Notion:")
            print(f"    Name: {status_obj.get('name')}")
            print(f"    Color: {status_obj.get('color')}")
            print(f"    ID: {status_obj.get('id')}")
        else:
            print(f"  Current status: None")
    else:
        print(f"  No Status property found!")

    print()

    # Get current properties hash
    current_hash = notion.extract_properties_snapshot(page)
    print(f"Step 3: Current properties hash")
    print(f"  Hash: {current_hash}\n")

    # Check stored state
    stored_state = state_manager.get_page_state(page_id)

    if stored_state:
        print(f"Step 4: Stored state (from last poll)")
        print(f"  Stored hash: {stored_state.get('properties_hash')}")
        print(f"  Last edited: {stored_state.get('last_edited_time')}")

        # Compare
        if current_hash == stored_state.get('properties_hash'):
            print(f"\n  Result: NO CHANGE DETECTED (hashes match)")
        else:
            print(f"\n  Result: CHANGE DETECTED! (hashes differ)")
            print(f"  This should trigger a notification!")
    else:
        print(f"Step 4: No stored state found")
        print(f"  This is the first time seeing this page")
        print(f"  Will store current state, no notification sent")

    print("\n" + "=" * 70)
    print("To test status change detection:")
    print("1. Note the current status above")
    print("2. Go to Notion and change the status")
    print("3. Run this script again to see if hash changes")
    print("4. Then run the poller to get the notification")
    print("=" * 70)

if __name__ == "__main__":
    main()

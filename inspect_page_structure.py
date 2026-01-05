"""
Inspect the actual structure of APP_TaskTracks pages to understand properties.
"""

from src.config_manager import ConfigManager
from src.notion_service import NotionService
import json

def main():
    print("Inspecting APP_TaskTracks page structure...\n")
    print("=" * 70)

    config = ConfigManager()
    notion = NotionService(config.get_notion_secret())

    # The APP_TaskTracks database ID
    app_tasktracks_id = "2cda0944-0d09-80fe-b16c-e5af4b874d92"

    # Query the database
    db_pages = notion.query_database(app_tasktracks_id, is_data_source=False)

    if not db_pages:
        print("No pages found!")
        return

    # Inspect the first page in detail
    page = db_pages[0]

    print("FIRST PAGE STRUCTURE:\n")
    print(f"Page ID: {page.get('id')}")
    print(f"Object type: {page.get('object')}")
    print(f"URL: {page.get('url')}")
    print(f"Last edited: {page.get('last_edited_time')}")
    print()

    print("PROPERTIES:")
    print("-" * 70)
    properties = page.get('properties', {})

    for prop_name, prop_data in properties.items():
        print(f"\nProperty: '{prop_name}'")
        print(f"  Type: {prop_data.get('type')}")

        # Show the actual data
        if prop_data.get('type') == 'title':
            title_content = prop_data.get('title', [])
            if title_content:
                print(f"  Title text: {title_content[0].get('plain_text', 'N/A')}")
            else:
                print(f"  Title text: (empty)")
        elif prop_data.get('type') == 'status':
            status_obj = prop_data.get('status')
            if status_obj:
                print(f"  Status name: {status_obj.get('name')}")
                print(f"  Status color: {status_obj.get('color')}")
            else:
                print(f"  Status: (empty)")
        elif prop_data.get('type') == 'select':
            select_obj = prop_data.get('select')
            if select_obj:
                print(f"  Select value: {select_obj.get('name')}")
            else:
                print(f"  Select: (empty)")
        elif prop_data.get('type') == 'date':
            date_obj = prop_data.get('date')
            if date_obj:
                print(f"  Date: {date_obj.get('start')}")
            else:
                print(f"  Date: (empty)")
        else:
            # Show raw data for other types
            print(f"  Data: {json.dumps(prop_data, indent=4)}")

    print("\n" + "=" * 70)
    print("\nTesting title extraction:")
    title = notion.extract_page_title(page)
    print(f"Extracted title: '{title}'")

    print("\n" + "=" * 70)
    print("\nAll property names in this database:")
    for prop_name in properties.keys():
        print(f"  - {prop_name}")

if __name__ == "__main__":
    main()

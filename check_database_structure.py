"""
Check the structure of APP_TaskTracks database and its nested pages.
"""

from src.config_manager import ConfigManager
from src.notion_service import NotionService

def main():
    print("Checking APP_TaskTracks database structure...\n")
    print("=" * 70)

    config = ConfigManager()
    notion = NotionService(config.get_notion_secret())

    # The APP_TaskTracks database ID (from diagnostic)
    app_tasktracks_id = "2cda0944-0d09-80fe-b16c-e5af4b874d92"

    print(f"Database ID: {app_tasktracks_id}\n")

    # Query the database
    try:
        db_pages = notion.query_database(app_tasktracks_id, is_data_source=False)
        print(f"Found {len(db_pages)} pages in database\n")

        # Check each page for child pages
        for i, page in enumerate(db_pages[:5], 1):  # Check first 5
            page_id = page.get('id')
            title = notion.extract_page_title(page)
            last_edited = page.get('last_edited_time')

            print(f"{i}. {title}")
            print(f"   ID: {page_id}")
            print(f"   Last edited: {last_edited}")

            # Check for child pages
            try:
                blocks = notion.get_block_children(page_id)
                child_pages = [b for b in blocks if b.get('type') == 'child_page']

                if child_pages:
                    print(f"   Has {len(child_pages)} child pages:")
                    for child in child_pages[:3]:  # Show first 3
                        child_id = child.get('id')
                        # Try to get child page details
                        try:
                            child_page = notion.get_page(child_id)
                            child_title = notion.extract_page_title(child_page)
                            child_edited = child_page.get('last_edited_time')
                            print(f"      - {child_title} (edited: {child_edited})")
                        except Exception as e:
                            print(f"      - ID: {child_id} (couldn't get details)")
                else:
                    print(f"   No child pages")
            except Exception as e:
                print(f"   Error checking blocks: {e}")

            print()

        if len(db_pages) > 5:
            print(f"... and {len(db_pages) - 5} more pages\n")

    except Exception as e:
        print(f"ERROR querying database: {e}")

    print("=" * 70)

if __name__ == "__main__":
    main()

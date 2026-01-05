"""
Find pages inside the APP_TaskTracks database specifically.
"""

from src.config_manager import ConfigManager
from src.notion_service import NotionService

def main():
    print("Searching for APP_TaskTracks database and its pages...\n")

    config = ConfigManager()
    notion = NotionService(config.get_notion_secret())

    # First, find the APP (Android/IOS) page
    print("Step 1: Finding 'APP (Android/IOS)' page...")
    pages = notion.search("APP")

    app_page = None
    for page in pages:
        title = notion.extract_page_title(page)
        if "APP" in title and "Android" in title:
            app_page = page
            print(f"  Found: {title}")
            print(f"  ID: {page.get('id')}")
            break

    if not app_page:
        print("  ERROR: Could not find 'APP (Android/IOS)' page")
        return

    # Now search for databases
    print("\nStep 2: Searching for databases...")
    all_results = notion.search("")

    databases = [r for r in all_results if r.get('object') == 'database']
    print(f"  Found {len(databases)} databases total")

    # Look for APP_TaskTracks database
    app_db = None
    for db in databases:
        title = notion.extract_page_title(db)
        print(f"    - {title} (ID: {db.get('id')})")
        if "TaskTrack" in title or "APP" in title:
            app_db = db
            print(f"      ^ This might be APP_TaskTracks!")

    if not app_db:
        print("\n  WARNING: Could not find APP_TaskTracks database")
        print("  Please manually find it in Notion and share it with integration")
        return

    # Query the database for its pages
    print(f"\nStep 3: Querying database '{notion.extract_page_title(app_db)}'...")
    db_id = app_db.get('id')

    try:
        db_pages = notion.query_database(db_id)
        print(f"  Found {len(db_pages)} pages inside database")

        for i, page in enumerate(db_pages[:10], 1):
            title = notion.extract_page_title(page)
            last_edited = page.get('last_edited_time')
            print(f"    {i}. {title} (edited: {last_edited})")

        if len(db_pages) > 10:
            print(f"    ... and {len(db_pages) - 10} more pages")

        print("\n" + "=" * 70)
        print("SOLUTION:")
        print("=" * 70)
        print(f"\nThe poller needs to query this database directly!")
        print(f"Database ID: {db_id}")
        print("\nI'll update the poller to include database queries.")

    except Exception as e:
        print(f"  ERROR querying database: {e}")
        print("  Make sure the database is shared with the integration!")

if __name__ == "__main__":
    main()

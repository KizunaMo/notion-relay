"""
Comprehensive diagnostic tool to see EVERYTHING the integration can access.
"""

from src.config_manager import ConfigManager
from src.notion_service import NotionService

def main():
    print("=" * 70)
    print("NOTION INTEGRATION ACCESS DIAGNOSTIC")
    print("=" * 70)

    config = ConfigManager()
    notion = NotionService(config.get_notion_secret())

    # 1. Search for everything
    print("\n1. SEARCHING FOR ALL ACCESSIBLE CONTENT...")
    all_results = notion.search("")

    pages = []
    databases = []
    data_sources = []
    other = []

    for item in all_results:
        obj_type = item.get('object')
        if obj_type == 'page':
            pages.append(item)
        elif obj_type == 'database':
            databases.append(item)
        elif obj_type == 'data_source':
            data_sources.append(item)
        else:
            other.append(item)

    print(f"\n   Total items found: {len(all_results)}")
    print(f"   - Pages: {len(pages)}")
    print(f"   - Databases (old): {len(databases)}")
    print(f"   - Data Sources (new): {len(data_sources)}")
    print(f"   - Other: {len(other)}")

    # 2. Look for APP and TaskTrack
    print("\n" + "=" * 70)
    print("2. LOOKING FOR APP-RELATED CONTENT...")
    print("=" * 70)

    app_page = None
    app_database = None

    # Search in pages
    print("\n   Pages containing 'APP' or 'TaskTrack':")
    for page in pages:
        title = notion.extract_page_title(page)
        if any(keyword.lower() in title.lower() for keyword in ['app', 'android', 'ios', 'task', 'track']):
            print(f"   - {title}")
            print(f"     ID: {page.get('id')}")
            print(f"     Type: {page.get('object')}")
            if "APP" in title and "Android" in title:
                app_page = page
                print(f"     >>> THIS IS THE APP PAGE!")

    # Search in data sources
    print("\n   Data Sources containing 'APP' or 'TaskTrack':")
    for ds in data_sources:
        title = notion.extract_page_title(ds)
        if any(keyword.lower() in title.lower() for keyword in ['app', 'android', 'ios', 'task', 'track']):
            print(f"   - {title}")
            print(f"     ID: {ds.get('id')}")
            print(f"     Type: {ds.get('object')}")
            if "TaskTrack" in title:
                app_database = ds
                print(f"     >>> THIS MIGHT BE APP_TASKTRACKS!")

    # Search in databases
    print("\n   Databases containing 'APP' or 'TaskTrack':")
    for db in databases:
        title = notion.extract_page_title(db)
        if any(keyword.lower() in title.lower() for keyword in ['app', 'android', 'ios', 'task', 'track']):
            print(f"   - {title}")
            print(f"     ID: {db.get('id')}")
            print(f"     Type: {db.get('object')}")
            if "TaskTrack" in title:
                app_database = db
                print(f"     >>> THIS MIGHT BE APP_TASKTRACKS!")

    # 3. Check if database is inline (inside the APP page blocks)
    if app_page and not app_database:
        print("\n" + "=" * 70)
        print("3. CHECKING FOR INLINE DATABASES IN APP PAGE...")
        print("=" * 70)

        try:
            page_id = app_page.get('id')
            blocks = notion.get_block_children(page_id)

            print(f"\n   Found {len(blocks)} blocks in APP page:")
            for i, block in enumerate(blocks[:20], 1):
                block_type = block.get('type')
                block_id = block.get('id')

                if block_type in ['child_database', 'database']:
                    print(f"   {i}. [DATABASE BLOCK] Type: {block_type}, ID: {block_id}")
                    print(f"      >>> FOUND INLINE DATABASE!")
                    app_database = block
                else:
                    print(f"   {i}. Type: {block_type}")

        except Exception as e:
            print(f"\n   Error getting blocks: {e}")

    # 4. Try to query the database if found
    if app_database:
        print("\n" + "=" * 70)
        print("4. QUERYING THE DATABASE...")
        print("=" * 70)

        db_id = app_database.get('id')
        db_title = notion.extract_page_title(app_database) if app_database.get('object') in ['page', 'database', 'data_source'] else "Inline Database"

        print(f"\n   Database: {db_title}")
        print(f"   ID: {db_id}")
        print(f"   Type: {app_database.get('object')}")

        try:
            # Try to query as database - determine if it's a data_source type
            is_data_source = app_database.get('object') == 'data_source'
            if not is_data_source:
                # For block types, try to retrieve to check type
                try:
                    db_obj = notion.get_database(db_id)
                    is_data_source = db_obj.get('object') == 'data_source'
                except:
                    # If can't retrieve, try both - start with httpx for old databases
                    is_data_source = False

            db_pages = notion.query_database(db_id, is_data_source=is_data_source)
            print(f"\n   SUCCESS! Found {len(db_pages)} pages in database:")

            for i, page in enumerate(db_pages[:10], 1):
                title = notion.extract_page_title(page)
                last_edited = page.get('last_edited_time')
                page_id = page.get('id')
                print(f"   {i}. {title}")
                print(f"      ID: {page_id}")
                print(f"      Last edited: {last_edited}")

            if len(db_pages) > 10:
                print(f"   ... and {len(db_pages) - 10} more")

        except Exception as e:
            print(f"\n   ERROR querying database: {e}")
            print(f"   This means the database exists but can't be queried")

    # 5. Summary
    print("\n" + "=" * 70)
    print("SUMMARY & RECOMMENDATIONS")
    print("=" * 70)

    if app_database:
        print("\n✅ APP_TASKTRACKS FOUND!")
        print(f"\n   Database ID: {app_database.get('id')}")
        print(f"   Type: {app_database.get('object')}")
        print("\n   NEXT STEPS:")
        print("   1. I'll update the poller to include this database")
        print("   2. The poller will query this database directly")
        print("   3. Changes to pages inside will be detected!")
    else:
        print("\n❌ APP_TASKTRACKS NOT FOUND")
        print("\n   Possible issues:")
        print("   1. Database not shared with integration")
        print("   2. Database has different name")
        print("   3. API permission issue")
        print("\n   PLEASE CHECK:")
        print("   - Open APP (Android/IOS) page in Notion")
        print("   - Find the database (table view)")
        print("   - Click '...' menu on the database")
        print("   - Click 'Share'")
        print("   - Invite 'TCIT_TaskTracking' integration")

    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()

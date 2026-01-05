"""
Find and display all pages to verify which ones are being tracked.
"""

from src.config_manager import ConfigManager
from src.notion_service import NotionService

def main():
    print("Searching for all accessible pages...\n")
    print("=" * 70)

    config = ConfigManager()
    notion = NotionService(config.get_notion_secret())

    # Search for pages
    pages = notion.search_recent_pages(page_size=100)

    print(f"\nFound {len(pages)} pages total\n")

    # Group by parent/hierarchy
    databases = []
    regular_pages = []

    for page in pages:
        title = notion.extract_page_title(page)
        page_id = page.get('id')
        parent = page.get('parent', {})
        parent_type = parent.get('type')
        last_edited = page.get('last_edited_time')

        # Check if it's in a database
        if parent_type == 'database_id':
            databases.append({
                'title': title,
                'id': page_id,
                'parent_db': parent.get('database_id'),
                'last_edited': last_edited
            })
        else:
            regular_pages.append({
                'title': title,
                'id': page_id,
                'parent_type': parent_type,
                'last_edited': last_edited
            })

    print("\n" + "=" * 70)
    print("REGULAR PAGES")
    print("=" * 70)
    for i, page in enumerate(regular_pages, 1):
        print(f"\n{i}. {page['title']}")
        print(f"   ID: {page['id']}")
        print(f"   Parent: {page['parent_type']}")
        print(f"   Last edited: {page['last_edited']}")

    print("\n" + "=" * 70)
    print("DATABASE PAGES (Pages in databases)")
    print("=" * 70)
    for i, page in enumerate(databases, 1):
        print(f"\n{i}. {page['title']}")
        print(f"   ID: {page['id']}")
        print(f"   Database: {page['parent_db']}")
        print(f"   Last edited: {page['last_edited']}")

    print("\n" + "=" * 70)
    print(f"\nSUMMARY:")
    print(f"  Regular pages: {len(regular_pages)}")
    print(f"  Database pages: {len(databases)}")
    print(f"  Total: {len(pages)}")
    print("\n" + "=" * 70)

    # Check for your specific structure
    print("\nLooking for your structure:")
    print("  TCIT → APP (Android/IOS) → APP_TaskTracks")
    print("\nSearching for 'APP' or 'TaskTrack' in titles...")

    found = []
    for page in pages:
        title = notion.extract_page_title(page)
        if any(keyword.lower() in title.lower() for keyword in ['app', 'android', 'ios', 'task', 'track']):
            found.append({
                'title': title,
                'id': page.get('id'),
                'last_edited': page.get('last_edited_time')
            })

    if found:
        print(f"\nFound {len(found)} matching pages:")
        for page in found:
            print(f"  - {page['title']} (edited: {page['last_edited']})")
    else:
        print("\nNo pages found with those keywords.")
        print("Possible issues:")
        print("  1. Pages not shared with integration")
        print("  2. Different naming")
        print("  3. Nested in private workspace")

    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()

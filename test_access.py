"""
Quick test to verify Notion integration can access pages.
"""

from src.config_manager import ConfigManager
from src.notion_service import NotionService

def main():
    print("Testing Notion API access...\n")

    # Initialize
    config = ConfigManager()
    notion = NotionService(config.get_notion_secret())

    # Test 1: List users
    print("Test 1: Listing users in workspace...")
    try:
        users = notion.list_users()
        print(f"[OK] Found {len(users)} users:")
        for user in users:
            name = user.get('name', 'Unknown')
            user_type = user.get('type', 'Unknown')
            print(f"  - {name} ({user_type})")
    except Exception as e:
        print(f"[ERROR] {e}")

    # Test 2: Search for pages
    print("\nTest 2: Searching for pages...")
    try:
        pages = notion.search_recent_pages()
        print(f"[OK] Found {len(pages)} pages:")
        for page in pages[:10]:  # Show first 10
            title = notion.extract_page_title(page)
            last_edited = page.get('last_edited_time', 'Unknown')
            print(f"  - {title} (edited: {last_edited})")

        if len(pages) == 0:
            print("\n[WARNING] No pages found!")
            print("\nThis means:")
            print("1. You haven't shared any pages with your integration yet")
            print("2. OR your integration doesn't have access to any content")
            print("\nHow to fix:")
            print("1. Open a Notion page")
            print("2. Click 'Share' (top right)")
            print("3. Click 'Invite'")
            print("4. Search for your integration name")
            print("5. Add it to grant access")
            print("6. Repeat for any pages/databases you want to monitor")

    except Exception as e:
        print(f"[ERROR] {e}")

    # Test 3: General search
    print("\nTest 3: General search (no filters)...")
    try:
        results = notion.search("")
        print(f"[OK] Found {len(results)} items total (pages + databases)")

        databases = [r for r in results if r.get('object') == 'database']
        pages = [r for r in results if r.get('object') == 'page']

        print(f"  - {len(databases)} databases")
        print(f"  - {len(pages)} pages")

        if databases:
            print("\n  Databases:")
            for db in databases[:5]:
                title = notion.extract_page_title(db)
                print(f"    - {title}")

    except Exception as e:
        print(f"[ERROR] {e}")

if __name__ == "__main__":
    main()

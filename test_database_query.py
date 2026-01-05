"""
Test database query to identify the issue.
"""

from src.config_manager import ConfigManager
from notion_client import Client

def main():
    config = ConfigManager()
    client = Client(auth=config.get_notion_secret())

    # Search for databases
    print("Searching for databases...")
    all_results = client.search(query="")

    databases = [item for item in all_results.get("results", [])
                 if item.get('object') in ['database', 'data_source']]

    print(f"Found {len(databases)} databases\n")

    if databases:
        # Try the first database
        db = databases[0]
        db_id = db.get('id')
        db_type = db.get('object')

        print(f"Testing database:")
        print(f"  ID: {db_id}")
        print(f"  Type: {db_type}")

        # Check what methods are available
        print(f"\nAvailable methods on client.databases:")
        print(dir(client.databases))

        print(f"\nAvailable methods on client.data_sources:")
        print(dir(client.data_sources))

        # Try using data_sources endpoint if it's a data_source type
        if db_type == 'data_source':
            try:
                print(f"\nAttempting to query using data_sources.query()...")
                result = client.data_sources.query(data_source_id=db_id)
                pages = result.get("results", [])
                print(f"SUCCESS! Found {len(pages)} pages")
                return
            except AttributeError:
                print(f"data_sources doesn't have query method either")
            except Exception as e:
                print(f"ERROR: {e}")

        # Try httpx direct request
        try:
            print(f"\nAttempting httpx direct POST...")
            import httpx
            response = httpx.post(
                f"https://api.notion.com/v1/databases/{db_id}/query",
                headers={
                    "Authorization": f"Bearer {config.get_notion_secret()}",
                    "Notion-Version": "2022-06-28",
                    "Content-Type": "application/json"
                },
                json={}
            )
            result = response.json()
            pages = result.get("results", [])
            print(f"SUCCESS! Found {len(pages)} pages")
        except Exception as e:
            print(f"ERROR: {e}")
            print(f"Error type: {type(e)}")

if __name__ == "__main__":
    main()

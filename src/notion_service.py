from notion_client import Client
from typing import Dict, List, Any


class NotionService:
    """Service for interacting with Notion API."""

    def __init__(self, integration_secret: str):
        """
        Initialize the Notion service.

        Args:
            integration_secret: Notion integration secret token
        """
        self.integration_secret = integration_secret
        self.client = Client(auth=integration_secret)

    def get_database(self, database_id: str) -> Dict[str, Any]:
        """
        Retrieve a database.

        Args:
            database_id: The ID of the database

        Returns:
            Database object
        """
        return self.client.databases.retrieve(database_id=database_id)

    def query_database(self, database_id: str, filter_params: Dict = None, is_data_source: bool = False) -> List[Dict[str, Any]]:
        """
        Query a database with optional filters.

        Args:
            database_id: The ID of the database or data source
            filter_params: Optional filter parameters
            is_data_source: True if this is a data_source type (new Notion databases)

        Returns:
            List of database entries
        """
        params = {}
        if filter_params:
            params["filter"] = filter_params

        # Use data_sources endpoint for new-style databases
        if is_data_source:
            params["data_source_id"] = database_id
            response = self.client.data_sources.query(**params)
        else:
            # For old-style databases, try direct httpx request
            import httpx
            response_http = httpx.post(
                f"https://api.notion.com/v1/databases/{database_id}/query",
                headers={
                    "Authorization": f"Bearer {self.integration_secret}",
                    "Notion-Version": "2022-06-28",
                    "Content-Type": "application/json"
                },
                json=params
            )
            response = response_http.json()

        return response.get("results", [])

    def get_page(self, page_id: str) -> Dict[str, Any]:
        """
        Retrieve a page.

        Args:
            page_id: The ID of the page

        Returns:
            Page object
        """
        return self.client.pages.retrieve(page_id=page_id)

    def search(self, query: str) -> List[Dict[str, Any]]:
        """
        Search for pages and databases.

        Args:
            query: Search query string

        Returns:
            List of search results
        """
        response = self.client.search(query=query)
        return response.get("results", [])

    def list_users(self) -> List[Dict[str, Any]]:
        """
        List all users in the workspace.

        Returns:
            List of users
        """
        response = self.client.users.list()
        return response.get("results", [])

    def search_recent_pages(self, page_size: int = 100) -> List[Dict[str, Any]]:
        """
        Search for pages sorted by last_edited_time.

        Args:
            page_size: Number of results to return (max 100)

        Returns:
            List of page objects sorted by most recently edited
        """
        response = self.client.search(
            filter={"property": "object", "value": "page"},
            sort={"timestamp": "last_edited_time", "direction": "descending"},
            page_size=min(page_size, 100)
        )
        return response.get("results", [])

    def get_page_comments(self, page_id: str) -> List[Dict[str, Any]]:
        """
        List all comments on a page.

        Args:
            page_id: The page ID

        Returns:
            List of comment objects
        """
        response = self.client.comments.list(block_id=page_id)
        return response.get("results", [])

    def get_block_children(self, block_id: str) -> List[Dict[str, Any]]:
        """
        Get child blocks for content preview.

        Args:
            block_id: The block/page ID

        Returns:
            List of block objects
        """
        response = self.client.blocks.children.list(block_id=block_id)
        return response.get("results", [])

    def get_user(self, user_id: str) -> Dict[str, Any]:
        """
        Fetch user details by ID.

        Args:
            user_id: The user ID

        Returns:
            User object
        """
        return self.client.users.retrieve(user_id=user_id)

    def extract_page_title(self, page: Dict[str, Any]) -> str:
        """
        Extract title from page object.

        Args:
            page: Page object from Notion API

        Returns:
            Page title string
        """
        properties = page.get("properties", {})

        # Try common title property names
        for prop_name in ["Task name", "Name", "Title", "title", "name"]:
            if prop_name in properties:
                prop = properties[prop_name]
                if prop and prop.get("type") == "title" and prop.get("title"):
                    title_parts = prop["title"]
                    if title_parts:
                        return "".join([t.get("plain_text", "") for t in title_parts])

        # If no specific property name matched, search for any property with type "title"
        for prop_name, prop in properties.items():
            if prop and prop.get("type") == "title":
                title_parts = prop.get("title", [])
                if title_parts:
                    return "".join([t.get("plain_text", "") for t in title_parts])

        return "Untitled"

    def extract_page_url(self, page: Dict[str, Any]) -> str:
        """
        Extract URL from page object.

        Args:
            page: Page object from Notion API

        Returns:
            Page URL string
        """
        return page.get("url", "")

    def extract_properties_snapshot(self, page: Dict[str, Any]) -> str:
        """
        Create hashable snapshot of properties.

        Args:
            page: Page object from Notion API

        Returns:
            MD5 hash of properties
        """
        import hashlib
        import json

        props = page.get("properties", {})
        snapshot = {}

        for key in sorted(props.keys()):
            prop = props[key]
            if not prop or not isinstance(prop, dict):
                snapshot[key] = None
                continue

            prop_type = prop.get("type")

            # Extract value based on property type
            try:
                if prop_type == "title":
                    title_list = prop.get("title", [])
                    value = "".join([t.get("plain_text", "") for t in title_list]) if title_list else ""
                elif prop_type == "rich_text":
                    text_list = prop.get("rich_text", [])
                    value = "".join([t.get("plain_text", "") for t in text_list]) if text_list else ""
                elif prop_type == "number":
                    value = prop.get("number")
                elif prop_type == "select":
                    select_obj = prop.get("select")
                    value = select_obj.get("name") if select_obj else None
                elif prop_type == "multi_select":
                    multi_list = prop.get("multi_select", [])
                    value = ",".join([item.get("name", "") for item in multi_list]) if multi_list else ""
                elif prop_type == "date":
                    date_obj = prop.get("date")
                    value = date_obj.get("start") if date_obj else None
                elif prop_type == "checkbox":
                    value = prop.get("checkbox")
                elif prop_type == "url":
                    value = prop.get("url")
                elif prop_type == "status":
                    status_obj = prop.get("status")
                    value = status_obj.get("name") if status_obj else None
                elif prop_type == "people":
                    people_list = prop.get("people", [])
                    value = ",".join([p.get("id", "") for p in people_list]) if people_list else ""
                elif prop_type == "files":
                    files_list = prop.get("files", [])
                    value = str(len(files_list))  # Just track count
                elif prop_type == "relation":
                    relation_list = prop.get("relation", [])
                    value = ",".join([r.get("id", "") for r in relation_list]) if relation_list else ""
                elif prop_type == "created_by":
                    created_by_obj = prop.get("created_by")
                    value = created_by_obj.get("id") if created_by_obj else None
                elif prop_type == "created_time":
                    value = prop.get("created_time")
                elif prop_type == "last_edited_by":
                    edited_by_obj = prop.get("last_edited_by")
                    value = edited_by_obj.get("id") if edited_by_obj else None
                elif prop_type == "last_edited_time":
                    value = prop.get("last_edited_time")
                else:
                    value = str(prop)  # Fallback

                snapshot[key] = value
            except Exception:
                # If any error extracting this property, just skip it
                snapshot[key] = None

        # Create stable hash
        return hashlib.md5(json.dumps(snapshot, sort_keys=True).encode()).hexdigest()

    def extract_comment_text(self, comment: Dict[str, Any]) -> str:
        """
        Extract plain text from comment.

        Args:
            comment: Comment object from Notion API

        Returns:
            Comment text string
        """
        rich_text = comment.get("rich_text", [])
        if rich_text:
            return "".join([t.get("plain_text", "") for t in rich_text])
        return "No comment text"

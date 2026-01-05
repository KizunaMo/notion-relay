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

    def query_database(self, database_id: str, filter_params: Dict = None) -> List[Dict[str, Any]]:
        """
        Query a database with optional filters.

        Args:
            database_id: The ID of the database
            filter_params: Optional filter parameters

        Returns:
            List of database entries
        """
        params = {"database_id": database_id}
        if filter_params:
            params["filter"] = filter_params

        response = self.client.databases.query(**params)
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

import json
import os
from typing import Dict, List, Any, Optional


class StateManager:
    """Manages persistent state for polling-based change detection."""

    def __init__(self, state_path: str = None):
        """
        Initialize the state manager.

        Args:
            state_path: Path to the state.json file. Defaults to state/state.json
        """
        if state_path is None:
            # Get the project root directory
            current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            state_path = os.path.join(current_dir, 'state', 'state.json')

        self.state_path = state_path
        self.state = self.load_state()

    def load_state(self) -> Dict[str, Any]:
        """Load state from JSON file."""
        if not os.path.exists(self.state_path):
            # Initialize with empty state
            return {
                "pages": {},
                "last_poll_time": None,
                "version": 1
            }

        try:
            with open(self.state_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load state file: {e}")
            print("Initializing with empty state")
            return {
                "pages": {},
                "last_poll_time": None,
                "version": 1
            }

    def save_state(self) -> None:
        """Persist state to JSON file."""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.state_path), exist_ok=True)

            with open(self.state_path, 'w', encoding='utf-8') as f:
                json.dump(self.state, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving state file: {e}")

    def get_page_state(self, page_id: str) -> Optional[Dict[str, Any]]:
        """
        Get stored state for a page.

        Args:
            page_id: The page ID

        Returns:
            Page state dict or None if not found
        """
        return self.state.get("pages", {}).get(page_id)

    def update_page_state(self, page_id: str, last_edited: str,
                          props_hash: str, comment_ids: List[str],
                          title: str = "", url: str = "") -> None:
        """
        Update page state.

        Args:
            page_id: The page ID
            last_edited: Last edited timestamp
            props_hash: Hash of properties
            comment_ids: List of comment IDs
            title: Page title (for reference)
            url: Page URL (for reference)
        """
        if "pages" not in self.state:
            self.state["pages"] = {}

        self.state["pages"][page_id] = {
            "last_edited_time": last_edited,
            "properties_hash": props_hash,
            "comment_ids": comment_ids,
            "title": title,
            "url": url
        }

    def get_last_poll_time(self) -> Optional[str]:
        """Get timestamp of last successful poll."""
        return self.state.get("last_poll_time")

    def set_last_poll_time(self, timestamp: str) -> None:
        """
        Update last poll timestamp.

        Args:
            timestamp: ISO 8601 timestamp string
        """
        self.state["last_poll_time"] = timestamp

    def get_all_tracked_pages(self) -> Dict[str, Dict[str, Any]]:
        """
        Get all tracked pages.

        Returns:
            Dictionary of page_id -> page_state
        """
        return self.state.get("pages", {})

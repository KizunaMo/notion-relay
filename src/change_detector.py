from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class Change:
    """Represents a detected change in Notion."""
    type: str  # 'comment', 'property', or 'content'
    page_id: str
    page_title: str
    page_url: str
    details: Dict[str, Any]


class ChangeDetector:
    """Detects changes by comparing current and stored state."""

    def __init__(self, notion_service):
        """
        Initialize change detector.

        Args:
            notion_service: NotionService instance for fetching details
        """
        self.notion = notion_service

    def detect_changes(self, page: Dict[str, Any],
                      stored_state: Optional[Dict[str, Any]],
                      current_comment_ids: List[str]) -> List[Change]:
        """
        Detect all changes for a page.

        Args:
            page: Current page object from Notion
            stored_state: Previously stored state for this page
            current_comment_ids: Current list of comment IDs

        Returns:
            List of Change objects
        """
        changes = []
        page_id = page.get("id")
        page_title = self.notion.extract_page_title(page)
        page_url = self.notion.extract_page_url(page)

        # If no stored state, this is a new page - don't notify
        if stored_state is None:
            return changes

        # Detect new comments
        stored_comment_ids = stored_state.get("comment_ids", [])
        new_comment_ids = self.detect_new_comments(current_comment_ids, stored_comment_ids)

        if new_comment_ids:
            changes.append(Change(
                type='comment',
                page_id=page_id,
                page_title=page_title,
                page_url=page_url,
                details={'new_comment_ids': new_comment_ids}
            ))

        # Detect property changes
        current_props_hash = self.notion.extract_properties_snapshot(page)
        stored_props_hash = stored_state.get("properties_hash", "")

        if self.detect_property_changes(current_props_hash, stored_props_hash):
            changes.append(Change(
                type='property',
                page_id=page_id,
                page_title=page_title,
                page_url=page_url,
                details={'page': page}
            ))

        # Detect content changes
        current_last_edited = page.get("last_edited_time", "")
        stored_last_edited = stored_state.get("last_edited_time", "")

        if self.detect_content_changes(current_last_edited, stored_last_edited):
            # Only add content change if no property change
            # (property changes also update last_edited_time)
            if not any(c.type == 'property' for c in changes):
                changes.append(Change(
                    type='content',
                    page_id=page_id,
                    page_title=page_title,
                    page_url=page_url,
                    details={'page': page}
                ))

        return changes

    def detect_new_comments(self, current_comment_ids: List[str],
                           stored_comment_ids: List[str]) -> List[str]:
        """
        Find new comment IDs.

        Args:
            current_comment_ids: Current list of comment IDs
            stored_comment_ids: Stored list of comment IDs

        Returns:
            List of new comment IDs
        """
        current_set = set(current_comment_ids)
        stored_set = set(stored_comment_ids)
        return list(current_set - stored_set)

    def detect_property_changes(self, current_props_hash: str,
                                stored_props_hash: str) -> bool:
        """
        Detect property updates.

        Args:
            current_props_hash: Hash of current properties
            stored_props_hash: Hash of stored properties

        Returns:
            True if properties changed
        """
        return current_props_hash != stored_props_hash and stored_props_hash != ""

    def detect_content_changes(self, current_last_edited: str,
                               stored_last_edited: str) -> bool:
        """
        Detect content updates.

        Args:
            current_last_edited: Current last_edited_time
            stored_last_edited: Stored last_edited_time

        Returns:
            True if content changed
        """
        return current_last_edited != stored_last_edited and stored_last_edited != ""

    def get_comment_details(self, page_id: str, comment_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch details for a specific comment.

        Args:
            page_id: The page ID
            comment_id: The comment ID

        Returns:
            Comment object or None
        """
        try:
            comments = self.notion.get_page_comments(page_id)
            for comment in comments:
                if comment.get("id") == comment_id:
                    return comment
            return None
        except Exception as e:
            print(f"Error fetching comment details: {e}")
            return None

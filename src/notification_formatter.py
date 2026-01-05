from typing import Dict, Any
from src.change_detector import Change


class NotificationFormatter:
    """Formats detected changes into Discord-ready notifications."""

    def __init__(self, notion_service, discord_service):
        """
        Initialize notification formatter.

        Args:
            notion_service: NotionService instance
            discord_service: DiscordService instance
        """
        self.notion = notion_service
        self.discord = discord_service

    def send_change_notification(self, change: Change) -> bool:
        """
        Format and send notification for a change.

        Args:
            change: Change object

        Returns:
            True if notification sent successfully
        """
        if change.type == 'comment':
            return self._send_comment_notification(change)
        elif change.type == 'property':
            return self._send_property_notification(change)
        elif change.type == 'content':
            return self._send_content_notification(change)
        else:
            print(f"Unknown change type: {change.type}")
            return False

    def _send_comment_notification(self, change: Change) -> bool:
        """Send notification for new comment(s)."""
        try:
            new_comment_ids = change.details.get('new_comment_ids', [])

            # Send notification for each new comment
            success_count = 0
            for comment_id in new_comment_ids:
                # Fetch comment details
                comments = self.notion.get_page_comments(change.page_id)
                comment = next((c for c in comments if c.get("id") == comment_id), None)

                if not comment:
                    continue

                # Extract comment text
                comment_text = self.notion.extract_comment_text(comment)

                # Get author info
                created_by_obj = comment.get("created_by")
                author_id = created_by_obj.get("id") if created_by_obj else None
                author_name = "Unknown"
                if author_id:
                    try:
                        user = self.notion.get_user(author_id)
                        author_name = user.get("name") or user.get("person", {}).get("email") or "Unknown"
                    except Exception:
                        pass

                # Send notification
                if self.discord.send_comment_notification(
                    comment_text=comment_text,
                    author_name=author_name,
                    page_title=change.page_title,
                    page_url=change.page_url
                ):
                    success_count += 1

            return success_count > 0

        except Exception as e:
            print(f"Error sending comment notification: {e}")
            return False

    def _send_property_notification(self, change: Change) -> bool:
        """Send notification for property update."""
        try:
            page = change.details.get('page')
            if not page:
                return False

            # Extract properties as a simple dict
            properties = page.get("properties", {})
            if not properties:
                return False

            changed_props = {}

            for prop_name, prop_data in properties.items():
                if not prop_data or not isinstance(prop_data, dict):
                    continue

                prop_type = prop_data.get("type")

                # Extract value based on type
                try:
                    if prop_type == "title":
                        title_list = prop_data.get("title", [])
                        value = "".join([t.get("plain_text", "") for t in title_list]) if title_list else ""
                    elif prop_type == "rich_text":
                        text_list = prop_data.get("rich_text", [])
                        value = "".join([t.get("plain_text", "") for t in text_list]) if text_list else ""
                    elif prop_type == "number":
                        value = prop_data.get("number")
                    elif prop_type == "select":
                        select_obj = prop_data.get("select")
                        value = select_obj.get("name") if select_obj else None
                    elif prop_type == "multi_select":
                        multi_list = prop_data.get("multi_select", [])
                        value = ", ".join([item.get("name", "") for item in multi_list]) if multi_list else ""
                    elif prop_type == "date":
                        date_obj = prop_data.get("date")
                        value = date_obj.get("start") if date_obj else None
                    elif prop_type == "checkbox":
                        value = "✓" if prop_data.get("checkbox") else "✗"
                    elif prop_type == "url":
                        value = prop_data.get("url")
                    elif prop_type == "status":
                        status_obj = prop_data.get("status")
                        value = status_obj.get("name") if status_obj else None
                    elif prop_type == "people":
                        people_list = prop_data.get("people", [])
                        value = ", ".join([p.get("name", "Unknown") for p in people_list]) if people_list else ""
                    else:
                        continue  # Skip unsupported types

                    if value:
                        changed_props[prop_name] = value
                except Exception as e:
                    # Skip properties that cause errors
                    continue

            # Get author info
            last_edited_by_obj = page.get("last_edited_by")
            last_edited_by = last_edited_by_obj.get("id") if last_edited_by_obj else None
            author_name = "Unknown"
            if last_edited_by:
                try:
                    user = self.notion.get_user(last_edited_by)
                    author_name = user.get("name") or user.get("person", {}).get("email") or "Unknown"
                except Exception:
                    pass

            # Send notification
            return self.discord.send_property_update_notification(
                page_title=change.page_title,
                page_url=change.page_url,
                changed_properties=changed_props,
                author_name=author_name
            )

        except Exception as e:
            print(f"Error sending property notification: {e}")
            return False

    def _send_content_notification(self, change: Change) -> bool:
        """Send notification for content update."""
        try:
            page = change.details.get('page')
            if not page:
                return False

            # Get author info
            last_edited_by_obj = page.get("last_edited_by")
            last_edited_by = last_edited_by_obj.get("id") if last_edited_by_obj else None
            author_name = "Unknown"
            if last_edited_by:
                try:
                    user = self.notion.get_user(last_edited_by)
                    author_name = user.get("name") or user.get("person", {}).get("email") or "Unknown"
                except Exception:
                    pass

            # Get content preview
            content_preview = None
            try:
                blocks = self.notion.get_block_children(change.page_id)
                content_preview = self._extract_content_preview(blocks)
            except Exception:
                pass

            # Send notification
            return self.discord.send_content_update_notification(
                page_title=change.page_title,
                page_url=change.page_url,
                author_name=author_name,
                content_preview=content_preview
            )

        except Exception as e:
            print(f"Error sending content notification: {e}")
            return False

    def _extract_content_preview(self, blocks: list) -> str:
        """Extract preview text from blocks."""
        preview_parts = []

        for block in blocks[:3]:  # First 3 blocks
            block_type = block.get('type')
            block_data = block.get(block_type, {})
            rich_text = block_data.get('rich_text', [])

            if rich_text:
                text = "".join([t.get('plain_text', '') for t in rich_text])
                if text:
                    if block_type == 'heading_1':
                        preview_parts.append(f"# {text}")
                    elif block_type == 'heading_2':
                        preview_parts.append(f"## {text}")
                    elif block_type == 'heading_3':
                        preview_parts.append(f"### {text}")
                    elif block_type == 'bulleted_list_item':
                        preview_parts.append(f"• {text}")
                    elif block_type == 'numbered_list_item':
                        preview_parts.append(f"1. {text}")
                    else:
                        preview_parts.append(text)

        return "\n".join(preview_parts) if preview_parts else "Content updated"

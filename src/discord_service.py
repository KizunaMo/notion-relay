import requests
from typing import Dict, Any, Optional


class DiscordService:
    """Service for sending notifications to Discord via webhooks."""

    def __init__(self, webhook_url: str):
        """
        Initialize the Discord service.

        Args:
            webhook_url: Discord webhook URL
        """
        self.webhook_url = webhook_url

    def send_message(self, content: str, username: Optional[str] = None) -> bool:
        """
        Send a simple text message to Discord.

        Args:
            content: The message content
            username: Optional custom username for the webhook

        Returns:
            True if successful, False otherwise
        """
        payload = {"content": content}
        if username:
            payload["username"] = username

        return self._send_webhook(payload)

    def send_embed(self, title: str, description: str, color: int = 0x5865F2,
                   fields: list = None, url: Optional[str] = None) -> bool:
        """
        Send an embed message to Discord.

        Args:
            title: Embed title
            description: Embed description
            color: Embed color (decimal color code)
            fields: List of field dicts with 'name', 'value', and optional 'inline'
            url: Optional URL for the title

        Returns:
            True if successful, False otherwise
        """
        embed = {
            "title": title,
            "description": description,
            "color": color
        }

        if url:
            embed["url"] = url

        if fields:
            embed["fields"] = fields

        payload = {"embeds": [embed]}

        return self._send_webhook(payload)

    def send_notion_update(self, page_title: str, page_url: str,
                          properties: Dict[str, Any]) -> bool:
        """
        Send a notification about a Notion page update.

        Args:
            page_title: Title of the Notion page
            page_url: URL to the Notion page
            properties: Dictionary of properties to display

        Returns:
            True if successful, False otherwise
        """
        fields = []
        for key, value in properties.items():
            fields.append({
                "name": key,
                "value": str(value),
                "inline": True
            })

        return self.send_embed(
            title=f"Notion Update: {page_title}",
            description="A page was updated in Notion",
            url=page_url,
            fields=fields,
            color=0x000000  # Black for Notion
        )

    def send_comment_notification(self, comment_text: str, author_name: str,
                                  page_title: str, page_url: str) -> bool:
        """
        Send notification for a new comment.

        Args:
            comment_text: The comment content
            author_name: Name of the comment author
            page_title: Title of the page
            page_url: URL to the page

        Returns:
            True if successful
        """
        return self.send_embed(
            title=f"💬 New Comment on '{page_title}'",
            description=comment_text[:500],  # Limit length
            url=page_url,
            fields=[
                {"name": "Author", "value": author_name, "inline": True},
                {"name": "Page", "value": f"[{page_title}]({page_url})", "inline": True}
            ],
            color=0x2ECC71  # Green
        )

    def send_property_update_notification(self, page_title: str, page_url: str,
                                          changed_properties: Dict[str, Any],
                                          author_name: str) -> bool:
        """
        Send notification for page property updates.

        Args:
            page_title: Title of the page
            page_url: URL to the page
            changed_properties: Dictionary of changed properties
            author_name: Name of the user who made changes

        Returns:
            True if successful
        """
        fields = [
            {"name": "Updated By", "value": author_name, "inline": False}
        ]

        for prop_name, prop_value in list(changed_properties.items())[:10]:  # Limit to 10 fields
            fields.append({
                "name": prop_name,
                "value": str(prop_value)[:100] if prop_value else "Empty",  # Limit length
                "inline": True
            })

        return self.send_embed(
            title=f"📝 Properties Updated: '{page_title}'",
            description="Page properties have been modified",
            url=page_url,
            fields=fields,
            color=0xF39C12  # Orange
        )

    def send_content_update_notification(self, page_title: str, page_url: str,
                                         author_name: str,
                                         content_preview: str = None) -> bool:
        """
        Send notification for page content updates.

        Args:
            page_title: Title of the page
            page_url: URL to the page
            author_name: Name of the user who made changes
            content_preview: Optional preview of content changes

        Returns:
            True if successful
        """
        description = content_preview if content_preview else "Page content has been updated"

        return self.send_embed(
            title=f"✏️ Content Updated: '{page_title}'",
            description=description[:500],  # Limit length
            url=page_url,
            fields=[
                {"name": "Updated By", "value": author_name, "inline": True}
            ],
            color=0x3498DB  # Blue
        )

    def _send_webhook(self, payload: Dict[str, Any]) -> bool:
        """
        Send a webhook request to Discord.

        Args:
            payload: The JSON payload to send

        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.post(
                self.webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"Error sending Discord webhook: {e}")
            return False

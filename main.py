"""
Notion Relay - Main Entry Point

This script demonstrates how to use the Notion and Discord services
to read data from Notion and send notifications to Discord.
"""

from src.config_manager import ConfigManager
from src.notion_service import NotionService
from src.discord_service import DiscordService


def main():
    """Main application entry point."""
    print("Notion Relay - Starting...")

    # Load configuration
    try:
        config = ConfigManager()
        print("Configuration loaded successfully")
    except (FileNotFoundError, ValueError) as e:
        print(f"Configuration error: {e}")
        return

    # Initialize services
    try:
        notion = NotionService(config.get_notion_secret())
        discord = DiscordService(config.get_discord_webhook())
        print("Services initialized successfully")
    except ValueError as e:
        print(f"Service initialization error: {e}")
        return

    # Example: List users in the workspace
    print("\nFetching Notion users...")
    try:
        users = notion.list_users()
        print(f"Found {len(users)} users in the workspace")

        # Send a notification to Discord
        discord.send_message(
            content=f"Notion Relay connected! Found {len(users)} users in workspace.",
            username="Notion Relay"
        )
        print("Notification sent to Discord")

    except Exception as e:
        print(f"Error: {e}")
        discord.send_message(
            content=f"Error in Notion Relay: {str(e)}",
            username="Notion Relay"
        )

    print("\nNotion Relay - Complete!")


if __name__ == "__main__":
    main()

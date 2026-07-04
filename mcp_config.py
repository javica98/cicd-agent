"""
MCP Server Configuration
========================
Defines the MCP servers used by the orchestrator for external integrations.

Each server runs as a child process (stdio transport) and exposes tools
that Claude can call during a conversation. Tokens live here — agents
never see them directly.

Servers:
    github  — Read PRs, post comments, update review status
    slack   — Send notifications to channels

Requirements:
    Node.js >= 18  (for npx to run the MCP servers)
    npm packages are downloaded automatically on first run via npx.

Environment variables (set in .env):
    GITHUB_TOKEN          — GitHub personal access token (repo scope)
    SLACK_BOT_TOKEN       — Slack bot OAuth token (xoxb-...)
    SLACK_TEAM_ID         — Slack workspace ID (T...)
"""

import os
from typing import Any


def github_server() -> dict[str, Any]:
    """
    GitHub MCP server.
    Tools available to Claude:
        - get_pull_request(owner, repo, pullNumber)
        - get_pull_request_diff(owner, repo, pullNumber)
        - create_issue_comment(owner, repo, issueNumber, body)
        - create_pull_request_review(owner, repo, pullNumber, event, body)
        - list_pull_request_files(owner, repo, pullNumber)
        - get_file_contents(owner, repo, path, branch)
    """
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise EnvironmentError("GITHUB_TOKEN is required for GitHub MCP server")

    return {
        "type": "stdio",
        "name": "github",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-github"],
        "env": {
            "GITHUB_PERSONAL_ACCESS_TOKEN": token,
        },
    }


def slack_server() -> dict[str, Any] | None:
    """
    Slack MCP server. Returns None if Slack is not configured.
    Tools available to Claude:
        - slack_post_message(channel_id, text)
        - slack_list_channels()
    """
    bot_token = os.getenv("SLACK_BOT_TOKEN")
    team_id = os.getenv("SLACK_TEAM_ID")

    if not bot_token or not team_id:
        return None  # Slack is optional

    return {
        "type": "stdio",
        "name": "slack",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-slack"],
        "env": {
            "SLACK_BOT_TOKEN": bot_token,
            "SLACK_TEAM_ID": team_id,
        },
    }


def get_active_servers() -> list[dict[str, Any]]:
    """Return list of all configured MCP servers (skips unconfigured optional ones)."""
    servers = []

    try:
        servers.append(github_server())
    except EnvironmentError as e:
        raise  # GitHub is required

    slack = slack_server()
    if slack:
        servers.append(slack)

    return servers

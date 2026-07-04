"""
CI/CD Code Review Agent
=======================
Orchestrates 4 parallel subagents to review a pull request and
synthesizes their findings into a single GitHub comment.

External integrations (GitHub, Slack) go through MCP servers — tokens
never touch the agent code itself.

Usage:
    # Review a PR directly
    python agent.py --repo owner/repo --pr 42

    # Review from a local diff file (no GitHub token needed)
    python agent.py --diff path/to/changes.diff

Environment variables required:
    ANTHROPIC_API_KEY   — Anthropic API key
    GITHUB_TOKEN        — GitHub personal access token (repo scope)

Environment variables optional:
    SLACK_BOT_TOKEN          — Slack bot token for notifications
    SLACK_TEAM_ID            — Slack workspace ID
    SLACK_CHANNEL_ID         — Channel to post notifications (default: #code-review)
    CLAUDE_MODEL             — Override orchestrator + Sonnet subagents model
    CLAUDE_MODEL_HAIKU       — Override Haiku subagents model
"""

import asyncio
import os
import sys
import argparse
from pathlib import Path
from dataclasses import dataclass

import anthropic
from dotenv import load_dotenv

from mcp_config import get_active_servers

load_dotenv()

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

AGENTS_DIR = Path(__file__).parent / ".claude" / "agents"
SKILLS_DIR = Path(__file__).parent / ".claude" / "skills"

# Orchestrator + synthesis always use Sonnet (complex reasoning)
ORCHESTRATOR_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")

# Per-subagent models:
#   Sonnet  → security + testing (need deep reasoning)
#   Haiku   → style + docs (mechanical pattern matching, ~20x cheaper)
_SONNET = os.getenv("CLAUDE_MODEL",       "claude-sonnet-4-6")
_HAIKU  = os.getenv("CLAUDE_MODEL_HAIKU", "claude-haiku-4-5-20251001")

SUBAGENT_MODELS: dict[str, str] = {
    "security-reviewer": _SONNET,
    "testing-validator": _SONNET,
    "style-checker":     _HAIKU,
    "docs-checker":      _HAIKU,
}

MCP_BETA = "mcp-client-2025-04-04"

SUBAGENTS = [
    "security-reviewer",
    "testing-validator",
    "style-checker",
    "docs-checker",
]

AGENT_SKILLS: dict[str, list[str]] = {
    "security-reviewer":  ["security-best-practices"],
    "testing-validator":  ["testing-standards"],
    "style-checker":      ["code-style-guide"],
    "docs-checker":       ["documentation-requirements"],
}


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class SubagentResult:
    name: str
    output: str
    verdict: str          # BLOCK | WARN | PASS
    error: str | None = None


@dataclass
class ReviewResult:
    verdict: str
    summary: str
    reports: list[SubagentResult]
    github_comment: str


# ---------------------------------------------------------------------------
# Helpers: load agent definitions and skills
# ---------------------------------------------------------------------------

def load_agent_definition(agent_name: str) -> str:
    path = AGENTS_DIR / f"{agent_name}.md"
    if not path.exists():
        raise FileNotFoundError(f"Agent definition not found: {path}")
    return path.read_text(encoding="utf-8")


def load_skill(skill_name: str) -> str:
    skill_dir = SKILLS_DIR / skill_name
    parts = []
    skill_md = skill_dir / "SKILL.md"
    if skill_md.exists():
        parts.append(skill_md.read_text(encoding="utf-8"))
    refs_dir = skill_dir / "references"
    if refs_dir.exists():
        for ref_file in sorted(refs_dir.glob("*.md")):
            parts.append(f"\n\n---\n# Reference: {ref_file.name}\n\n")
            parts.append(ref_file.read_text(encoding="utf-8"))
    return "\n".join(parts)


def build_system_prompt(agent_name: str) -> str:
    definition = load_agent_definition(agent_name)
    skill_names = AGENT_SKILLS.get(agent_name, [])
    skill_content = "\n\n".join(load_skill(s) for s in skill_names)
    if skill_content:
        return f"{definition}\n\n---\n\n## Reference Material\n\n{skill_content}"
    return definition


# ---------------------------------------------------------------------------
# GitHub via MCP
# ---------------------------------------------------------------------------

async def fetch_pr_diff(
    client: anthropic.AsyncAnthropic,
    mcp_servers: list[dict],
    repo: str,
    pr_number: int,
) -> str:
    """
    Use the GitHub MCP server to fetch the diff for a pull request.
    Claude calls the MCP tool; we extract the diff from its response.
    """
    owner, repo_name = repo.split("/", 1)

    response = await client.beta.messages.create(
        model=ORCHESTRATOR_MODEL,
        max_tokens=8096,
        betas=[MCP_BETA],
        mcp_servers=mcp_servers,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Use the get_pull_request_diff tool to fetch the diff for "
                    f"owner={owner}, repo={repo_name}, pullNumber={pr_number}. "
                    f"Return ONLY the raw diff content, nothing else."
                ),
            }
        ],
    )

    # Extract text from response content blocks
    diff_parts = []
    for block in response.content:
        if hasattr(block, "text"):
            diff_parts.append(block.text)

    return "\n".join(diff_parts)


async def publish_results(
    client: anthropic.AsyncAnthropic,
    mcp_servers: list[dict],
    repo: str,
    pr_number: int,
    result: "ReviewResult",
) -> None:
    """
    Use GitHub MCP to post the review comment and set review status.
    Use Slack MCP (if configured) to send a notification on BLOCK/WARN.
    """
    owner, repo_name = repo.split("/", 1)

    github_event = {
        "BLOCK": "REQUEST_CHANGES",
        "WARN":  "COMMENT",
        "PASS":  "APPROVE",
    }[result.verdict]

    slack_channel = os.getenv("SLACK_CHANNEL_ID", "#code-review")

    # Build the instruction for Claude to call MCP tools
    has_slack = any(s["name"] == "slack" for s in mcp_servers)

    slack_instruction = ""
    if has_slack and result.verdict in ("BLOCK", "WARN"):
        emoji = ":x:" if result.verdict == "BLOCK" else ":warning:"
        slack_instruction = (
            f"\n\n3. Use slack_post_message to notify channel {slack_channel}:\n"
            f'   "{emoji} *Code Review {result.verdict}* — '
            f"{repo}#{pr_number}: {result.summary[:120]}"
            f'\\nhttps://github.com/{repo}/pull/{pr_number}"'
        )

    prompt = (
        f"Perform these GitHub actions for owner={owner}, repo={repo_name}, "
        f"PR #{pr_number}:\n\n"
        f"1. Use create_issue_comment to post this review comment:\n"
        f"```\n{result.github_comment}\n```\n\n"
        f"2. Use create_pull_request_review with event={github_event} and body="
        f'"Automated review verdict: {result.verdict}"'
        f"{slack_instruction}\n\n"
        f"Confirm each action as you complete it."
    )

    response = await client.beta.messages.create(
        model=ORCHESTRATOR_MODEL,
        max_tokens=2048,
        betas=[MCP_BETA],
        mcp_servers=mcp_servers,
        messages=[{"role": "user", "content": prompt}],
    )

    for block in response.content:
        if hasattr(block, "text") and block.text.strip():
            print(f"  → {block.text.strip()[:120]}")


# ---------------------------------------------------------------------------
# Core: run a single subagent (no MCP needed — analyzes text only)
# ---------------------------------------------------------------------------

async def run_subagent(
    client: anthropic.AsyncAnthropic,
    agent_name: str,
    diff: str,
) -> SubagentResult:
    """Run a single subagent against the diff. Subagents analyze text — no MCP needed."""
    print(f"  🔍 [{agent_name}] starting...")

    try:
        system_prompt = build_system_prompt(agent_name)

        model = SUBAGENT_MODELS[agent_name]
        message = await client.messages.create(
            model=model,
            max_tokens=4096,
            system=[{"type": "text", "text": system_prompt, "cache_control": {"type": "ephemeral"}}],
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Review the following code diff and produce your structured report.\n\n"
                        f"```diff\n{diff}\n```"
                    ),
                }
            ],
        )

        output = message.content[0].text

        verdict = "WARN"
        for line in reversed(output.splitlines()):
            line = line.strip()
            if line in ("BLOCK", "WARN", "PASS"):
                verdict = line
                break

        print(f"  ✅ [{agent_name}] ({model.split('-')[2]}) done — verdict: {verdict}")
        return SubagentResult(name=agent_name, output=output, verdict=verdict)

    except Exception as exc:
        print(f"  ❌ [{agent_name}] failed: {exc}")
        return SubagentResult(
            name=agent_name, output="", verdict="WARN", error=str(exc)
        )


# ---------------------------------------------------------------------------
# Core: synthesize 4 reports into one GitHub comment
# ---------------------------------------------------------------------------

async def synthesize_results(
    client: anthropic.AsyncAnthropic,
    reports: list[SubagentResult],
) -> ReviewResult:
    verdicts = [r.verdict for r in reports if not r.error]
    if "BLOCK" in verdicts:
        overall_verdict = "BLOCK"
    elif "WARN" in verdicts:
        overall_verdict = "WARN"
    else:
        overall_verdict = "PASS"

    reports_text = "\n\n---\n\n".join(
        f"### {r.name.upper()}\n\n{r.output}" if not r.error
        else f"### {r.name.upper()}\n\n⚠️ Agent failed: {r.error}"
        for r in reports
    )

    prompt = f"""You are the lead code reviewer. Synthesize these 4 subagent reports into a single GitHub PR comment.

## Subagent Reports

{reports_text}

## Instructions

Write a GitHub PR comment in Markdown:
1. Start with bold verdict: **VERDICT: {overall_verdict}**
2. 2-3 sentence executive summary
3. "Critical Issues" section (only if BLOCK verdicts exist)
4. "Warnings" section (only if WARN verdicts exist)
5. "Passed" section listing positives
6. "Next Steps" with numbered action items

Be concise. Merge related findings. Use GitHub Markdown."""

    message = await client.messages.create(
        model=ORCHESTRATOR_MODEL,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    github_comment = message.content[0].text

    lines = github_comment.splitlines()
    summary_lines = []
    for line in lines[1:]:
        if line.startswith("#"):
            break
        if line.strip():
            summary_lines.append(line.strip())
    summary = " ".join(summary_lines)[:200]

    return ReviewResult(
        verdict=overall_verdict,
        summary=summary,
        reports=reports,
        github_comment=github_comment,
    )


# ---------------------------------------------------------------------------
# Main orchestrator
# ---------------------------------------------------------------------------

async def review_pr(
    diff: str,
    repo: str | None = None,
    pr_number: int | None = None,
) -> ReviewResult:
    """
    Full pipeline:
      1. Run 4 subagents in parallel (text analysis, no MCP)
      2. Synthesize into final report
      3. Publish via MCP (GitHub comment + Slack notification)
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError("ANTHROPIC_API_KEY environment variable not set")

    client = anthropic.AsyncAnthropic(api_key=api_key)

    will_publish = bool(repo and pr_number)
    mcp_servers = get_active_servers() if will_publish else []

    print(f"\n{'='*60}")
    print(f"  CI/CD Code Review Agent")
    if repo and pr_number:
        print(f"  PR: {repo}#{pr_number}")
    print(f"  Orchestrator model : {ORCHESTRATOR_MODEL}")
    print(f"  Subagent models    : sonnet={_SONNET.split('-')[2]}, haiku={_HAIKU.split('-')[2]}")
    subagent_summary = ", ".join(f"{n}({SUBAGENT_MODELS[n].split('-')[2]})" for n in SUBAGENTS)
    print(f"  Subagents: {subagent_summary}")
    print(f"  MCP servers: {[s['name'] for s in mcp_servers] or 'none (dry run)'}")
    print(f"{'='*60}\n")

    # Step 1 — parallel subagents
    print("Step 1/3 — Running subagents in parallel...")
    tasks = [run_subagent(client, name, diff) for name in SUBAGENTS]
    reports: list[SubagentResult] = await asyncio.gather(*tasks)

    # Step 2 — synthesize
    print("\nStep 2/3 — Synthesizing results...")
    result = await synthesize_results(client, reports)

    # Step 3 — publish
    print("\nStep 3/3 — Publishing results...")
    if will_publish:
        await publish_results(client, mcp_servers, repo, pr_number, result)
    else:
        print("  (dry run — printing report to stdout)\n")
        print("─" * 60)
        print(result.github_comment)
        print("─" * 60)

    print(f"\n{'='*60}")
    print(f"  Final verdict: {result.verdict}")
    print(f"{'='*60}\n")

    return result


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="CI/CD Code Review Agent"
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--diff", metavar="FILE", help="Local .diff file (dry run)")
    source.add_argument("--pr", type=int, metavar="NUMBER", help="PR number (requires --repo)")
    parser.add_argument("--repo", metavar="OWNER/REPO", help="GitHub repository")
    return parser.parse_args()


async def main() -> None:
    args = parse_args()

    if args.diff:
        diff_path = Path(args.diff)
        if not diff_path.exists():
            print(f"Error: diff file not found: {diff_path}", file=sys.stderr)
            sys.exit(1)
        diff = diff_path.read_text(encoding="utf-8")
        await review_pr(diff=diff)

    elif args.pr:
        if not args.repo:
            print("Error: --repo is required when using --pr", file=sys.stderr)
            sys.exit(1)

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError("ANTHROPIC_API_KEY not set")

        client = anthropic.AsyncAnthropic(api_key=api_key)
        mcp_servers = get_active_servers()

        print(f"Fetching diff for {args.repo} PR #{args.pr} via GitHub MCP...")
        diff = await fetch_pr_diff(client, mcp_servers, args.repo, args.pr)
        await review_pr(diff=diff, repo=args.repo, pr_number=args.pr)


if __name__ == "__main__":
    asyncio.run(main())

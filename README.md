# CI/CD Code Review Agent

Automated pull request reviewer powered by Claude. When a PR is opened, 4 specialized subagents run in parallel to analyze it from different angles and post a structured review comment directly on GitHub.

## How it works

```
GitHub PR opened
       │
       ▼
  webhook.py          ← receives GitHub event
       │
       ▼
  agent.py            ← orchestrator
       │
       ├── security-reviewer  (claude-sonnet)  ← OWASP Top 10
       ├── testing-validator  (claude-sonnet)  ← coverage ≥ 75%
       ├── style-checker      (claude-haiku)   ← PEP8 / ESLint
       └── docs-checker       (claude-haiku)   ← docstrings / README
       │
       ▼
  Synthesized report
       │
       ▼
GitHub comment + review status (APPROVE / REQUEST_CHANGES)
       +
Slack notification (optional, BLOCK/WARN only)
```

Each subagent returns a verdict: `BLOCK`, `WARN`, or `PASS`. The most severe verdict wins.

## Project structure

```
.
├── agent.py              # Main orchestrator
├── webhook.py            # FastAPI webhook receiver
├── mcp_config.py         # MCP server definitions (GitHub, Slack)
├── requirements.txt
├── Dockerfile
├── .env.example
└── .claude/
    ├── agents/           # Subagent system prompts
    │   ├── security-reviewer.md
    │   ├── testing-validator.md
    │   ├── style-checker.md
    │   └── docs-checker.md
    └── skills/           # Reference material per subagent
        ├── security-best-practices/
        ├── testing-standards/
        ├── code-style-guide/
        └── documentation-requirements/
```

## Requirements

- Python 3.10+
- Node.js 18+ (for MCP servers via `npx`)
- An [Anthropic API key](https://console.anthropic.com/)
- A GitHub personal access token (scope: `repo`)

## Setup

```bash
# 1. Clone
git clone https://github.com/your-username/cicd-agent.git
cd cicd-agent

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env — set ANTHROPIC_API_KEY and GITHUB_TOKEN at minimum

# 4. Test locally with a diff file
python agent.py --diff your_changes.diff

# 5. Test against a real PR (requires GITHUB_TOKEN)
python agent.py --repo your-org/your-repo --pr 42
```

## Running the webhook server

```bash
# Start the server
uvicorn webhook:app --host 0.0.0.0 --port 8000 --reload

# Expose to internet for development (requires ngrok)
ngrok http 8000
```

Then register the webhook in GitHub:
> Repo → Settings → Webhooks → Add webhook
> - Payload URL: `https://<ngrok-url>/github-webhook`
> - Content type: `application/json`
> - Secret: same value as `GITHUB_WEBHOOK_SECRET` in your `.env`
> - Events: **Pull requests**

## Docker

```bash
docker build -t cicd-agent .
docker run -p 8000:8000 --env-file .env cicd-agent
```

## Configuration

| Variable | Required | Description |
|----------|----------|-------------|
| `ANTHROPIC_API_KEY` | ✅ | Anthropic API key |
| `GITHUB_TOKEN` | ✅ | GitHub PAT with `repo` scope |
| `GITHUB_WEBHOOK_SECRET` | ✅ | Secret set in GitHub webhook settings |
| `SLACK_BOT_TOKEN` | ❌ | Slack bot token for notifications |
| `SLACK_TEAM_ID` | ❌ | Slack workspace ID |
| `SLACK_CHANNEL_ID` | ❌ | Channel for notifications (default: `#code-review`) |
| `CLAUDE_MODEL` | ❌ | Override Sonnet model (default: `claude-sonnet-4-6`) |
| `CLAUDE_MODEL_HAIKU` | ❌ | Override Haiku model (default: `claude-haiku-4-5-20251001`) |

## Cost optimization

The agent uses two techniques to minimize API costs:

**Model tiering** — security and testing reviewers use Sonnet (deep reasoning required); style and docs reviewers use Haiku (~20x cheaper, sufficient for pattern matching).

**Prompt caching** — subagent system prompts are cached by Anthropic. The first PR of each session pays full price; subsequent PRs within the hour pay ~10%.

Estimated cost per review: ~$0.04–0.12 depending on diff size and cache state.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/github-webhook` | GitHub event receiver |
| `GET` | `/health` | Health check |
| `GET` | `/status` | Active and recent reviews |

## License

MIT

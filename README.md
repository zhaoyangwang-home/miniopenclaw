# MiniOpenClaw ⚒️

A small, Python implementation inspired by OpenClaw: an agent loop, persistent workspace memory, Telegram channel, heartbeat checks, and scheduled jobs.

## Implemented features

- LiteLLM/OpenRouter agent loop with tool calls and up to 20 iterations
- Workspace-scoped `read_file` and `write_file` tools
- Interactive shell approval through `run_command`
- Persistent CLI and Telegram conversation sessions
- Workspace personality and memory files:
  `SOUL.md`, `USER.md`, `MEMORY.md`, `AGENTS.md`, `BOOTSTRAP.md`, `HEARTBEAT.md`
- First-launch bootstrap flow
- Telegram allow-list filtering and chunked replies
- Shared inbound queue for Telegram, heartbeat, and cron events
- One-shot (`in:5m`), interval (`interval:3600`), and cron-expression schedules
- Configurable heartbeat active hours

## Requirements

- Python 3.10 or newer
- An OpenRouter API key
- A Telegram bot token for gateway mode

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
export OPENROUTER_API_KEY="your-key"
```

Optional model/workspace overrides:

```bash
export MINIOPENCLAW_MODEL="openrouter/anthropic/claude-sonnet-4-5"
export MINIOPENCLAW_WORKSPACE="$HOME/.miniopenclaw/workspace"
```

## Run the CLI

```bash
python3 main.py
python3 main.py "Summarize the files in my workspace"
```

The CLI prompts before running shell commands. Conversation history is stored under `~/.miniopenclaw/sessions/`.

## Run the Telegram gateway

```bash
python3 gateway.py
```

On first run, a default config is created at `~/.miniopenclaw/config.json`. Edit it:

```json
{
  "telegram": {
    "bot_token": "YOUR_BOT_TOKEN",
    "allow_from": ["YOUR_TELEGRAM_USER_ID"]
  },
  "heartbeat": {
    "enabled": true,
    "interval": "30m",
    "active_hours_start": "09:00",
    "active_hours_end": "22:00",
    "channel": "telegram",
    "chat_id": "YOUR_TELEGRAM_USER_ID"
  }
}
```

Get a bot token from `@BotFather` and a numeric user/chat ID from `@userinfobot`. Re-run `python3 gateway.py` after editing the config.

## Scheduling examples

The model can use these tools:

- `cron_add` with `in:5m`
- `cron_add` with `interval:3600`
- `cron_add` with `0 9 * * *`
- `cron_list`
- `cron_remove`

Jobs are stored in `~/.miniopenclaw/cron.json`.

## Workspace files

On first launch, templates are copied into `MINIOPENCLAW_WORKSPACE`:

- `SOUL.md` — personality and values
- `USER.md` — information about the user
- `MEMORY.md` — persistent learned facts
- `AGENTS.md` — operational instructions
- `BOOTSTRAP.md` — removed after initial setup
- `HEARTBEAT.md` — proactive checklist

## Project structure

```text
MiniOpenClaw/
├── agent/             # Agent loop, memory, system prompt
├── channels/          # Telegram adapter
├── config/            # JSON gateway configuration
├── cron/              # Persistent scheduling service
├── session/           # Conversation history
├── tools/             # File, shell, and cron tools
├── workspace-templates/
├── main.py            # CLI entry point
└── gateway.py         # Telegram gateway entry point
```

## Reference

The implementation follows the ideas in [Rebuilding OpenClaw from Scratch](https://github.com/jcdeichmann/rebuilding-openclaw-tutorial), adapted to this existing MiniOpenClaw codebase.

## License

See `LICENSE`.

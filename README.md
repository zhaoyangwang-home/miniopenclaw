# MiniOpenClaw

MiniOpenClaw is a small, open-source personal AI agent written in Python. It combines an OpenRouter/LiteLLM agent loop with workspace memory, file tools, shell-command confirmation, Telegram integration, heartbeat checks, and scheduled tasks.

## Features

### Implemented

- Tool-calling agent loop with LiteLLM and OpenRouter
- Interactive CLI and single-request mode
- Workspace-scoped `read_file` and `write_file` tools
- Shell command execution with interactive approval
- Persistent conversation history
- Workspace personality and memory files
- First-launch bootstrap instructions
- Telegram bot gateway
- Telegram user allow-list
- Chunked Telegram responses
- Shared event queue for Telegram, heartbeat, and cron events
- One-shot schedules such as `in:5m`
- Interval schedules such as `interval:3600`
- Standard cron expressions such as `0 9 * * *`
- Configurable heartbeat active hours

## How It Works

1. A message enters through the CLI or Telegram.
2. MiniOpenClaw sends the message, workspace context, and conversation history to the model.
3. The model may call a registered tool.
4. Tool results are returned to the model for further reasoning.
5. The loop continues until the model sends a final response or reaches the iteration limit.
6. Conversation messages are stored locally for future sessions.

## Requirements

- Python 3.10 or newer
- An OpenRouter API key
- A Telegram bot token for gateway mode

## Installation

Create a virtual environment and install dependencies:

```bash
cd MiniOpenClaw
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Set your OpenRouter API key:

```bash
export OPENROUTER_API_KEY="your-openrouter-api-key"
```

Optional environment variables:

```bash
export MINIOPENCLAW_MODEL="openrouter/anthropic/claude-sonnet-4-5"
export MINIOPENCLAW_WORKSPACE="$HOME/.miniopenclaw/workspace"
```

## Running the CLI

Interactive mode:

```bash
python3 main.py
```

Single-request mode:

```bash
python3 main.py "Summarize the files in my workspace"
python3 main.py "Write hello.txt containing Hello from MiniOpenClaw"
```

Shell commands require confirmation from the terminal. Conversation history is stored under:

```text
~/.miniopenclaw/sessions/
```

## Telegram Gateway

Start the gateway:

```bash
python3 gateway.py
```

The first run creates:

```text
~/.miniopenclaw/config.json
```

Edit the file with your Telegram bot token and numeric Telegram user ID:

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

Create a bot through `@BotFather`. Find your numeric Telegram user or chat ID using `@userinfobot`.

Only users listed in `telegram.allow_from` can send messages to the bot.

## Workspace Memory

At startup, MiniOpenClaw creates workspace templates if they do not already exist. The default workspace is:

```text
~/.miniopenclaw/workspace/
```

### Workspace files

- `SOUL.md` — personality, tone, and values
- `USER.md` — information about the user
- `MEMORY.md` — long-term notes worth retaining
- `AGENTS.md` — operating rules and tool instructions
- `BOOTSTRAP.md` — initial setup conversation
- `HEARTBEAT.md` — instructions for proactive heartbeat checks

Workspace files are loaded into the system prompt. `BOOTSTRAP.md` is seeded on first launch and can be removed after the initial setup is complete.

## Scheduled Jobs

The agent has access to cron tools:

- `cron_add` — schedule a job
- `cron_list` — list scheduled jobs
- `cron_remove` — remove a job

Examples:

```text
in:5m
interval:3600
0 9 * * *
```

Scheduled jobs are stored under:

```text
~/.miniopenclaw/cron.json
```

The heartbeat service reads `HEARTBEAT.md` and places automated instructions into the shared inbound queue. If no action is needed, the agent should respond with exactly:

```text
HEARTBEAT_OK
```

## Project Structure

```text
MiniOpenClaw/
├── agent/
│   ├── context.py       # Builds system context
│   ├── loop.py          # Agent/tool-calling loop
│   └── memory.py        # Workspace memory management
├── channels/
│   └── telegram.py      # Telegram adapter
├── config/
│   └── schema.py        # Gateway configuration
├── cron/
│   └── service.py       # Scheduled job service
├── session/
│   └── manager.py       # Local session persistence
├── tools/
│   ├── base.py          # Tool interface
│   ├── cron.py          # Cron tools
│   ├── exec.py          # Shell command tool
│   └── filesystem.py    # Workspace file tools
├── workspace-templates/
├── tests/
├── gateway.py           # Telegram gateway entry point
├── main.py              # CLI entry point
├── requirements.txt
└── README.md
```

## Security Notes

- File tools are restricted to `MINIOPENCLAW_WORKSPACE`.
- Shell commands require explicit interactive approval.
- Telegram accepts messages only from configured allowed users.
- API keys and Telegram tokens should remain in environment variables or local configuration, never in source control.

## Testing

Run the local test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Publishing Your Changes

From the project directory, check your changes, stage the files you want to publish, commit them, and push the commit to GitHub:

```bash
git status
git add README.md
git commit -m "docs: update README"
git push
```

Replace `README.md` and the commit message with the file and summary for your change. `git push` only uploads commits; it does not stage or commit uncommitted edits.

## Reference

This project is inspired by [Rebuilding OpenClaw from Scratch](https://github.com/jcdeichmann/rebuilding-openclaw-tutorial). It is an independent learning implementation built around the same core concepts.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

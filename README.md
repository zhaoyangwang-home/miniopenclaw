# MiniOpenClaw ⚒️

**A small, Python-based personal AI agent project inspired by OpenClaw.**

MiniOpenClaw is a small OpenClaw-style agent project built from the ground up. The aim is to make an assistant that can take a user request, use a limited set of tools, and keep useful context between interactions. This repository is an early learning project; the features below are plans unless marked as implemented.

## Project goals

- Accept and respond to user requests.
- Use a small, clearly defined set of tools.
- Keep relevant conversation or task context.
- Handle errors safely and explain what happened.
- Grow the system in small, understandable steps.

## Current status

The project currently has a basic Python entry point in `main.py`. It does not yet include an AI model connection, tools, persistent memory, or a chat interface.

## Project structure

```text
MiniOpenClaw/
├── main.py          # Application entry point
├── README.md        # Project documentation
├── .gitignore       # Files excluded from Git
└── .venv/           # Local Python environment (not committed)
```

## Getting started

### Requirements

- Python 3.10 or newer
- Git

### Run the current starter

```bash
python3 main.py
```

The current starter only prints a welcome message. No third-party packages are required yet.

## Roadmap

- [ ] Build a simple request-and-response loop
- [ ] Add an AI model provider behind a small interface
- [ ] Define a few useful tools and control how the agent can call them
- [ ] Add conversation history and persistent memory
- [ ] Add configuration, logging, and clear error handling
- [ ] Add tests and usage examples

## Tech stack

- **Language:** Python
- **Version control:** Git

## License

The repository includes a `LICENSE` file. See it for the applicable terms.

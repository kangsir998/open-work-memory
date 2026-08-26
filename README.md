# Open Work Memory

**Turn scattered work signals into a useful, local Markdown memory — without
turning your chat history into a surveillance archive.**

Open Work Memory is a small, local-first reference project for teams and
individuals who want a durable record of work context: what needs attention,
what was confirmed, who is connected to an item, and what changed over time.

```text
sanitized signals
      ↓
daily work log
      ↓
explicit confirmation
      ↓
people · work items · projects
      ↓
weekly trend and review
```

## Why it exists

Work context usually disappears into chats, meetings, and short-lived task
lists. A summary alone is not enough: it can confuse a model guess with a
fact, lose the relationship between people and work, or retain more private
content than necessary.

This project demonstrates a different approach:

- Keep source integrations optional and sanitize before storage.
- Create a daily operating log from body-free signals.
- Require an explicit `confirmed: true` before writing a durable work record.
- Export to ordinary Markdown that a person can inspect and edit.
- Preserve manual notes whenever automated sections refresh.

## What you get

After one command, a Markdown vault contains:

```text
Daily/2026-08-26.md              # What needed attention today
Analysis/2026-08-26.md           # Observable reply-structure signals
Information/relationships.md     # Confirmed people, work items, projects
Trends/last-7-days.md            # A rolling, reviewable activity trend
```

The project intentionally does **not** include a chat connector, credentials,
voice data, model provider configuration, employee scoring, or automatic
decisions. Bring your own compliant data source, or start with the included
synthetic JSON example.

## Quick start

Requirements: Python 3.11+.

```bash
git clone https://github.com/kangsir998/open-work-memory.git
cd open-work-memory
python -m venv .venv
.venv/bin/pip install -e . pytest
.venv/bin/pytest
.venv/bin/open-work-memory \
  --input examples/sanitized-input.json \
  --vault /tmp/open-work-memory-vault \
  --day 2026-08-26
```

Open `/tmp/open-work-memory-vault` in Obsidian or any Markdown editor.

## Input contract

The input is intentionally small and body-free:

```json
{
  "observations": [
    {
      "observed_at": "2026-08-26T09:30:00+08:00",
      "source": "direct",
      "state": "pending",
      "reply_dimensions": {"clarity": 4.0, "next_step": 3.0}
    }
  ],
  "items": [
    {
      "key": "design-review",
      "title": "Design review",
      "people": ["Person A"],
      "project_key": "launch",
      "confirmed": true
    }
  ]
}
```

`observations` are operational signals, not message bodies. Only confirmed
items appear in durable relationship pages.

## Privacy and safety model

| Principle | What it means in practice |
| --- | --- |
| No chat archive | The core package does not accept or write raw chat transcripts. |
| Confirmation before memory | Candidate information stays out of durable relationship pages until a person confirms it. |
| Human-editable output | Generated notes reserve a manual section and preserve it on refresh. |
| Local by default | The package has no network client, account, token, or telemetry. |
| No human judgment | Signals describe workflow state; they are not personality, emotion, health, or performance assessments. |

## Where it fits

- A personal work-review workflow in Obsidian.
- A privacy-conscious internal assistant prototype.
- A reference implementation for "daily log → confirmed memory" information
  architecture.
- A safe destination for sanitized exports from a calendar, meeting, or task
  system.

## Roadmap

- [ ] CSV and Markdown import adapters.
- [ ] Optional graph export for confirmed relationships.
- [ ] Configurable retention validation for upstream integrations.
- [ ] More synthetic examples and language packs.

## Contributing

Use synthetic, non-identifying fixtures only. Read
[CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) before
opening an issue or pull request.

## License

Licensed under the [Apache License 2.0](LICENSE).

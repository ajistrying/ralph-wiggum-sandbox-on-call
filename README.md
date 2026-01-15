# Ralph Wiggum Modal

An on-call autonomous coding agent that you can spin up from anywhere.

## Why This Exists

Basically, I got really caugth up in how simple the Ralph Wiggum loop is, and how it keeps trying until things work, with a clear and simple iteration constraint. After reading Matt Pocock's writeup (https://www.aihero.dev/getting-started-with-ralph) and Geoffrey Huntley's article that sparked the whole idea (https://ghuntley.com/ralph/), I realized I wanted to access this from more place than just my desk.

I wanted something that I could spin while in the bed, or while I'm on the go and an idea pops into my head, so that led to this project: a portable Ralph loop I can kick off from anywhere, and all it needs it the Github repo and the issue number that it needs to work on.

## Quick Start (for terminal users)

```bash
# 0. Create a Modal account
# https://modal.com

# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure Modal
pip install modal
modal setup
# If modal setup fails:
# python -m modal setup

# 3. Set up secrets (GitHub token + Anthropic key)
python setup_secrets.py

# 4. Run on an issue
modal run ralph_runner.py --repo owner/repo --issue 123
```

## SMS Webhook (Optional) (Still under development, but mostly working)

Want to send Ralph on a mission while you're out and about? Use Twilio SMS to send a command to Ralph.

0. Create a Twilio account: https://www.twilio.com
1. Configure Twilio credentials in `setup_secrets.py`
2. Deploy the webhook:

```bash
modal deploy ralph_runner.py
```

3. Point your Twilio SMS webhook to:

```
https://<your-modal-app-url>/sms
```

Message format:

```
owner/repo #123
```

## What You Need to Provide

- GitHub token with `repo` scope (or equivalent access) for the target repository.
- If using SMS: Twilio sender number and credentials (from the Twilio console).
- A repo where you’re okay with Ralph pushing a branch.

## What It Does

1. Spins up an isolated Modal sandbox
2. Clones your GitHub repository
3. Fetches the specified issue
4. Breaks it into discrete tasks (`TASKS.json`)
5. Loops through tasks with Claude until done
6. Commits changes and returns a report

## Files

| File | Purpose |
|------|---------|
| `ralph_runner.py` | Main implementation (Claude Code CLI) + SMS webhook |
| `setup_secrets.py` | Configure Modal secrets |
| `DOCUMENTATION.md` | Full documentation |
| `prompts/CLAUDE.md` | Instructions for Claude in sandbox |
| `scripts/monitor.py` | Monitor running sandboxes |
| `scripts/test_local.py` | Test setup locally |

## Requirements

- Python 3.10+
- [Modal account](https://modal.com)
- GitHub Personal Access Token
- Anthropic API Key
- Twilio account (optional, for SMS webhook)

## Usage

```bash
# Basic
modal run ralph_runner.py --repo myorg/myapp --issue 42

# Extended run (more iterations)
modal run ralph_runner.py --repo myorg/myapp --issue 42 --max-iterations 100

# Limit attempts per task before review-needed
modal run ralph_runner.py --repo myorg/myapp --issue 42 --max-attempts-per-task 5

# Custom branch
modal run ralph_runner.py --repo myorg/myapp --issue 42 --branch feature/my-feature

```

## Results and Output

- Ralph pushes a branch (default `ralph/issue-{n}`) if there are commits.
- No PR is opened automatically.
- The final report includes task status counts and recent git log.

## Modal run vs deploy

- `modal run` executes a one-off job and exits when the run completes.
- `modal deploy` publishes a long-lived app (e.g., the `/sms` webhook) that stays available until you undeploy it.
- More details: https://modal.com/docs/guide/apps

## Costs

- Modal: https://modal.com/pricing
- Anthropic (Claude Code): https://www.anthropic.com/pricing
- Twilio (SMS, if enabled): https://www.twilio.com/pricing

## How It Works

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Fetch Issue │ ──► │ Break into   │ ──► │   Loop:      │
│  from GitHub │     │   Tasks      │     │  Work on     │
└──────────────┘     └──────────────┘     │  next task   │
                                          │  until done  │
                                          └──────────────┘
```

## Security & Trust

- Use Modal secrets for all tokens; never commit credentials.
- Sandbox runs untrusted code; treat outputs as untrusted and review diffs.
- If you enable SMS, set `RALPH_ALLOWED_SENDERS` and `RALPH_ALLOWED_REPOS`.
- Keep iteration/attempt caps tight to control cost and blast radius.

See [DOCUMENTATION.md](./DOCUMENTATION.md) for full details.

## License

MIT
# ralph-wiggum-sandbox-on-call

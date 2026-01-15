# Ralph Wiggum Modal - Documentation

This document explains each file in the Ralph Wiggum Modal implementation and how they work together.

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [File Reference](#file-reference)
4. [Setup Guide](#setup-guide)
5. [Usage Examples](#usage-examples)
6. [Customization](#customization)
7. [Troubleshooting](#troubleshooting)

---

## Overview

Ralph Wiggum Modal is an implementation of the "Ralph Wiggum" autonomous coding technique using Modal's sandbox infrastructure. Named after The Simpsons character who never stops trying despite constant confusion, this system runs Claude in a loop to complete GitHub issues autonomously.

### What It Does

1. Spins up an isolated Modal sandbox
2. Clones your GitHub repository
3. Fetches a GitHub issue by number
4. Uses Claude to break the issue into discrete tasks
5. Iterates through tasks, having Claude implement each one
6. Commits changes after each iteration
7. Returns a comprehensive report when done

### Key Benefits

- **Isolated**: Each run happens in a fresh, isolated container
- **Scalable**: Modal handles infrastructure, scales to thousands of concurrent runs
- **Autonomous**: Works without human intervention for hours
- **Observable**: Progress logs and task tracking throughout
- **Safe**: Sandboxed execution prevents damage to your systems

---

## Architecture

```
┌────────────────────────────────────────────────────────────────────┐
│                         Your Machine                                │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  modal run ralph_runner.py --repo owner/repo --issue 123     │  │
│  └──────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│                         Modal Cloud                                 │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    Modal Sandbox                              │  │
│  │  ┌─────────────────────────────────────────────────────────┐ │  │
│  │  │  /workspace/                                             │ │  │
│  │  │  ├── repo/           # Cloned GitHub repository          │ │  │
│  │  │  ├── TASKS.json      # Task list with status tracking    │ │  │
│  │  │  ├── progress.txt    # Timestamped progress log          │ │  │
│  │  │  └── issue.json      # GitHub issue details              │ │  │
│  │  └─────────────────────────────────────────────────────────┘ │  │
│  │                                                               │  │
│  │  Tools: git, gh (GitHub CLI), claude-code, python            │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                     │
│  Secrets: ANTHROPIC_API_KEY, GH_TOKEN (Twilio optional)            │
└────────────────────────────────────────────────────────────────────┘
```

### The Loop

```
┌─────────────────┐
│  Start Sandbox  │
└────────┬────────┘
         ▼
┌─────────────────┐
│   Clone Repo    │
└────────┬────────┘
         ▼
┌─────────────────┐
│  Fetch Issue    │
└────────┬────────┘
         ▼
┌─────────────────┐
│ Break into Tasks│◄─────────────────────┐
└────────┬────────┘                      │
         ▼                               │
┌─────────────────┐                      │
│ Get Next Task   │                      │
└────────┬────────┘                      │
         ▼                               │
    ┌────────┐     Yes    ┌──────────┐  │
    │All Done│───────────►│  Report  │  │
    └────┬───┘            └──────────┘  │
         │ No                            │
         ▼                               │
┌─────────────────┐                      │
│  Claude Works   │                      │
│   on Task       │                      │
└────────┬────────┘                      │
         ▼                               │
┌─────────────────┐                      │
│  Commit Changes │                      │
└────────┬────────┘                      │
         ▼                               │
┌─────────────────┐                      │
│  Update Status  │──────────────────────┘
└─────────────────┘
```

### Task Statuses

- `pending`: queued for work
- `in_progress`: currently being worked on
- `completed`: finished successfully
- `blocked`: cannot proceed due to a hard blocker
- `work_needs_review`: work was attempted but no completion marker was emitted after multiple attempts

### SMS Webhook Flow (Optional)

```
Twilio SMS -> /sms webhook -> dispatch_ralph -> run_ralph_wiggum -> SMS status
```

---

## File Reference

### Core Files

#### `ralph_runner.py`

**Purpose**: Main implementation using Claude Code CLI

**Key Components**:

| Component | Description |
|-----------|-------------|
| `sandbox_image` | Modal image definition with git, gh, node, claude-code |
| `TASK_BREAKDOWN_PROMPT` | Template for breaking issues into tasks |
| `WORK_ON_TASK_PROMPT` | Template for working on individual tasks |
| `run_ralph_wiggum()` | Main function that orchestrates the loop |
| `log_progress()` | Appends timestamped logs to progress.txt |
| `get_tasks()` / `save_tasks()` | TASKS.json management |

**Usage**:
```bash
modal run ralph_runner.py --repo owner/repo --issue 123
modal run ralph_runner.py --repo owner/repo --issue 123 --max-iterations 50
modal run ralph_runner.py --repo owner/repo --issue 123 --branch feature/custom-name
```

**Configuration Options**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `repo` | Required | GitHub repo (owner/repo format) |
| `issue` | Required | Issue number to work on |
| `max_iterations` | 30 | Maximum loop iterations |
| `max_attempts_per_task` | 3 | Max attempts per task before review-needed |
| `branch` | `ralph/issue-{n}` | Branch name for commits |

---

#### `setup_secrets.py`

**Purpose**: Interactive configuration of Modal secrets

**What It Does**:
1. Prompts for GitHub Personal Access Token
2. Prompts for Anthropic API Key
3. Creates `ralph-wiggum-secrets` in Modal

**Required Secrets**:

| Secret | Purpose | How to Get |
|--------|---------|------------|
| `GH_TOKEN` | GitHub API access | github.com/settings/tokens |
| `ANTHROPIC_API_KEY` | Claude API access | console.anthropic.com |

**Optional (SMS Webhook)**:

| Secret | Purpose | How to Get |
|--------|---------|------------|
| `TWILIO_ACCOUNT_SID` | Twilio account | twilio.com/console |
| `TWILIO_AUTH_TOKEN` | Twilio auth token | twilio.com/console |
| `TWILIO_PHONE_NUMBER` | SMS sender number | twilio.com/console |
| `RALPH_ALLOWED_SENDERS` | Comma-separated E.164 allowlist | set manually |
| `RALPH_ALLOWED_REPOS` | Comma-separated repo allowlist | set manually |
| `RALPH_MAX_SMS_PER_HOUR` | Per-sender rate limit | set manually |

**Usage**:
```bash
python setup_secrets.py
```

---

### Prompt Files

#### `prompts/CLAUDE.md`

**Purpose**: Instructions placed in the sandbox for Claude to reference

**Contents**:
- Environment description (file locations)
- Workflow expectations
- Code quality standards
- Commit message format
- Completion marker formats

**How It's Used**:
This file is copied into the sandbox and can be referenced by Claude when working on tasks. It provides consistent guidelines across iterations.

---

### Utility Scripts

#### `scripts/test_local.py`

**Purpose**: Test components locally without Modal

**Tests Available**:

| Flag | Description |
|------|-------------|
| `--breakdown` | Test task breakdown with Claude API |
| `--modal` | Test Modal connection and secrets |
| `--all` | Run all tests |

**Usage**:
```bash
python scripts/test_local.py --all
python scripts/test_local.py --breakdown
```

---

#### `scripts/monitor.py`

**Purpose**: Monitor and manage running sandboxes

**Commands**:

| Flag | Description |
|------|-------------|
| `--list` | Show all active Ralph sandboxes |
| `--logs <id>` | Get progress logs from a sandbox |
| `--kill <id>` | Terminate a sandbox |

**Usage**:
```bash
python scripts/monitor.py --list
python scripts/monitor.py --logs sb-xxxxxxxxxxxx
python scripts/monitor.py --kill sb-xxxxxxxxxxxx
```

---

### Configuration Files

#### `requirements.txt`

**Purpose**: Python dependencies for local development

**Key Dependencies**:
- `modal>=0.64.0` - Modal SDK
- `pydantic>=2.0.0` - Data validation
- `fastapi>=0.110.0` - SMS webhook API
- `python-multipart>=0.0.9` - Form parsing for Twilio
- `twilio>=9.0.0` - SMS client + signature validation

---

## Setup Guide

### Prerequisites

1. **Python 3.10+**
2. **Modal Account**: Sign up at [modal.com](https://modal.com)
3. **GitHub Token**: Create at github.com/settings/tokens (needs `repo` scope)
4. **Anthropic API Key**: Get from console.anthropic.com

### Step-by-Step Setup

```bash
# 1. Clone this directory or copy files
cd ralph-wiggum-modal

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure Modal CLI
modal token new

# 4. Set up secrets
python setup_secrets.py

# 4a. (Optional) Configure Twilio credentials when prompted
#     This enables the /sms webhook for text-based dispatch.

# 5. Test the setup
python scripts/test_local.py --all

# 6. Run your first Ralph Wiggum loop
modal run ralph_runner.py --repo your-username/your-repo --issue 1
```

---

## Usage Examples

### Basic Usage

```bash
# Work on issue #42 in your repo
modal run ralph_runner.py --repo myorg/myapp --issue 42
```

### Extended Run

```bash
# Allow up to 100 iterations (for complex issues)
modal run ralph_runner.py --repo myorg/myapp --issue 42 --max-iterations 100
```

### Limit Attempts Per Task

```bash
# Mark tasks as review-needed after 5 attempts
modal run ralph_runner.py --repo myorg/myapp --issue 42 --max-attempts-per-task 5
```

### Custom Branch

```bash
# Use a specific branch name
modal run ralph_runner.py --repo myorg/myapp --issue 42 --branch feature/auth-system
```

### Monitoring a Run

```bash
# In another terminal, monitor progress
python scripts/monitor.py --list
python scripts/monitor.py --logs sb-xxxxxxxxxxxx
```

### SMS Webhook

```bash
# Deploy the webhook
modal deploy ralph_runner.py
```

Configure Twilio to POST inbound SMS to:

```
https://<your-modal-app-url>/sms
```

Message format:

```
owner/repo #123
```

---

## Customization

### Modifying Prompts

Edit the prompt templates in `ralph_runner.py`:

```python
TASK_BREAKDOWN_PROMPT = """Your custom prompt here..."""
WORK_ON_TASK_PROMPT = """Your custom work prompt..."""
```

### Changing the Sandbox Image

Add tools to the sandbox:

```python
sandbox_image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "curl", "your-tools-here")
    .pip_install("your-packages-here")
    .run_commands("custom setup commands")
)
```

### Adjusting Timeouts

```python
sb = modal.Sandbox.create(
    timeout=8 * 60 * 60,  # 8 hours
    # ...
)
```

### Adding Volume Persistence

```python
volume = modal.Volume.from_name("my-persistent-data", create_if_missing=True)

sb = modal.Sandbox.create(
    volumes={"/data": volume},
    # ...
)
```

---

## Troubleshooting

### Common Issues

#### "Secret not found"

```
modal.exception.NotFoundError: Secret 'ralph-wiggum-secrets' not found
```

**Fix**: Run `python setup_secrets.py`

---

#### "GitHub authentication failed"

```
gh: authentication required
```

**Fix**: Ensure your GH_TOKEN has `repo` scope and is valid

---

#### "Claude Code not found"

```
claude: command not found
```

**Fix**: Check the sandbox image build and ensure Claude Code CLI installed

---

#### "Timeout exceeded"

The sandbox hit its time limit.

**Fix**: Increase `max_iterations` or `timeout` parameter

---

#### "No tasks created"

Claude couldn't parse the issue into tasks.

**Fix**: Check the issue has a clear description. The fallback creates one task from the title.

---

### Debug Mode

Add verbose logging:

```python
sb = modal.Sandbox.create(
    verbose=True,  # Enable Modal debug logs
    # ...
)
```

### Viewing Raw Output

Check `/workspace/task_*_response.txt` files in the sandbox for Claude's full responses.

---

## Cost Considerations

### Modal Costs

- CPU: ~$0.0001/sec for 2 vCPU
- Memory: ~$0.00001/sec for 4GB
- **Typical run (1 hour)**: ~$0.40

### Anthropic Costs

- Claude Sonnet: ~$3/million input tokens, $15/million output tokens
- **Typical run**: $0.50-$5.00 depending on complexity

### Optimization Tips

1. Use `max_iterations` wisely - don't set too high
2. Keep issues focused and well-described
3. Use Sonnet for most tasks, Opus for complex ones
4. Monitor runs and terminate stuck sandboxes

---

## Security Notes

1. **Secrets**: Never commit API keys. Use Modal secrets.
2. **Sandbox Isolation**: Code runs in isolated containers
3. **GitHub Tokens**: Use tokens with minimal required permissions
4. **Network**: Sandboxes have internet access - be aware for private repos

---

## Contributing

To extend this implementation:

1. Fork and clone
2. Make changes
3. Test with `python scripts/test_local.py --all`
4. Run a real test with a simple issue
5. Submit PR

---

## References

- [Modal Sandboxes Documentation](https://modal.com/docs/guide/sandboxes)
- [Ralph Wiggum Technique - Matt Pocock](https://x.com/mattpocockuk/status/2007924876548637089)
- [Original Ralph Wiggum - Geoffrey Huntley](https://www.humanlayer.dev/blog/brief-history-of-ralph)
- [Anthropic Claude API](https://docs.anthropic.com/en/docs)

"""
Setup Modal Secrets for Ralph Wiggum

This script helps you configure the required secrets in Modal.
Run this once before using ralph_runner.py.
"""

import subprocess
import sys


def setup_secrets():
    """Interactive setup for Modal secrets."""

    print("=" * 60)
    print("  Ralph Wiggum - Secret Configuration")
    print("=" * 60)
    print()
    print("This script will help you configure the required secrets in Modal.")
    print("You'll need:")
    print("  1. GitHub Personal Access Token (with repo access)")
    print("  2. Anthropic API Key")
    print()

    # Check if Modal CLI is installed
    try:
        subprocess.run(["modal", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("ERROR: Modal CLI not found. Install it with:")
        print("  pip install modal")
        print("  modal token new")
        sys.exit(1)

    # Get secrets from user
    print("Enter your secrets (input will be visible):")
    print()

    gh_token = input("GitHub Token (ghp_...): ").strip()
    if not gh_token:
        print("ERROR: GitHub token is required")
        sys.exit(1)

    anthropic_key = input("Anthropic API Key (sk-ant-...): ").strip()
    if not anthropic_key:
        print("ERROR: Anthropic API key is required")
        sys.exit(1)

    print()
    use_twilio = input("Configure Twilio SMS webhook? (y/n): ").strip().lower() == "y"
    twilio_account_sid = ""
    twilio_auth_token = ""
    twilio_phone_number = ""
    allowed_senders = ""
    allowed_repos = ""
    max_sms_per_hour = ""

    if use_twilio:
        twilio_account_sid = input("Twilio Account SID (AC...): ").strip()
        twilio_auth_token = input("Twilio Auth Token: ").strip()
        twilio_phone_number = input("Twilio Phone Number (+1...): ").strip()
        allowed_senders = input("Allowed Senders (comma-separated, optional): ").strip()
        allowed_repos = input("Allowed Repos (owner/repo, comma-separated, optional): ").strip()
        max_sms_per_hour = input("Max SMS per sender per hour (default 5): ").strip()

    # Create the secret in Modal
    print()
    print("Creating Modal secret 'ralph-wiggum-secrets'...")

    cmd = ["modal", "secret", "create", "ralph-wiggum-secrets"]
    cmd.extend([
        f"GH_TOKEN={gh_token}",
        f"ANTHROPIC_API_KEY={anthropic_key}",
        f"GITHUB_TOKEN={gh_token}",  # Some tools use this variant
    ])

    if use_twilio:
        if twilio_account_sid:
            cmd.append(f"TWILIO_ACCOUNT_SID={twilio_account_sid}")
        if twilio_auth_token:
            cmd.append(f"TWILIO_AUTH_TOKEN={twilio_auth_token}")
        if twilio_phone_number:
            cmd.append(f"TWILIO_PHONE_NUMBER={twilio_phone_number}")
        if allowed_senders:
            cmd.append(f"RALPH_ALLOWED_SENDERS={allowed_senders}")
        if allowed_repos:
            cmd.append(f"RALPH_ALLOWED_REPOS={allowed_repos}")
        if max_sms_per_hour:
            cmd.append(f"RALPH_MAX_SMS_PER_HOUR={max_sms_per_hour}")

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        print("SUCCESS: Secrets configured!")
        print()
        print("You can now run Ralph Wiggum with:")
        print("  modal run ralph_runner.py --repo owner/repo --issue 123")
    else:
        if "already exists" in result.stderr:
            print("Secret 'ralph-wiggum-secrets' already exists.")
            update = input("Do you want to update it? (y/n): ").strip().lower()
            if update == 'y':
                # Delete and recreate
                subprocess.run(["modal", "secret", "delete", "ralph-wiggum-secrets", "--yes"],
                             capture_output=True)
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    print("SUCCESS: Secrets updated!")
                else:
                    print(f"ERROR: {result.stderr}")
        else:
            print(f"ERROR: {result.stderr}")


if __name__ == "__main__":
    setup_secrets()

#!/usr/bin/env python3
"""
Local test script for Ralph Wiggum logic.

This script tests basic setup without needing to spin up Modal sandboxes.
"""

import os
import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_modal_connection():
    """Test that Modal is configured correctly."""
    try:
        import modal
    except ImportError:
        print("Install modal: pip install modal")
        return

    print("Checking Modal configuration...")

    try:
        # Try to look up the app
        app = modal.App.lookup("ralph-wiggum-runner", create_if_missing=True)
        print(f"App ready: {app}")
    except Exception as e:
        print(f"Modal not configured: {e}")
        print("\nRun: modal token new")
        return

    # Check for secrets
    try:
        secret = modal.Secret.from_name("ralph-wiggum-secrets")
        print("Secrets configured!")
    except Exception as e:
        print(f"Secrets not found: {e}")
        print("\nRun: python setup_secrets.py")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Test Ralph Wiggum locally")
    parser.add_argument("--modal", action="store_true", help="Test Modal connection")
    parser.add_argument("--all", action="store_true", help="Run all tests")

    args = parser.parse_args()

    if args.all or args.modal:
        print("=" * 40)
        print("Testing Modal Connection")
        print("=" * 40)
        test_modal_connection()
        print()

    if not (args.all or args.modal):
        parser.print_help()

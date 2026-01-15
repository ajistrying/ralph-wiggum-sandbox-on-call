#!/usr/bin/env python3
"""
Monitor running Ralph Wiggum sandboxes.

This script shows the status of all active Ralph sandboxes
and can retrieve their logs.
"""

import modal
import json
from datetime import datetime


def list_sandboxes():
    """List all Ralph Wiggum sandboxes."""
    try:
        app = modal.App.lookup("ralph-wiggum-runner")
    except Exception:
        print("No Ralph Wiggum apps found")
        return []

    sandboxes = list(modal.Sandbox.list(app_id=app.app_id))

    print(f"Found {len(sandboxes)} sandbox(es)")
    print("-" * 60)

    for sb in sandboxes:
        print(f"ID: {sb.object_id}")
        print(f"  Created: {sb.created_at}")
        # Note: Status might not be directly available, this is illustrative
        print()

    return sandboxes


def get_sandbox_logs(sandbox_id: str):
    """Get logs from a specific sandbox."""
    try:
        sb = modal.Sandbox.from_id(sandbox_id)

        # Try to read progress file
        result = sb.exec("cat", "/workspace/progress.txt", timeout=10)
        progress = result.stdout.read()

        print("Progress Log:")
        print("-" * 40)
        print(progress if progress else "(empty)")

        # Get tasks status
        result = sb.exec("cat", "/workspace/TASKS.json", timeout=10)
        tasks_json = result.stdout.read()

        try:
            tasks = json.loads(tasks_json)
            print("\nTasks:")
            print("-" * 40)
            for t in tasks:
                status_emoji = {
                    "pending": " ",
                    "in_progress": " ",
                    "completed": " ",
                    "blocked": " ",
                }.get(t["status"], " ")
                print(f"  {status_emoji} [{t['status']:12}] {t['id']}: {t['description'][:40]}")
        except:
            print("\nCould not parse tasks")

    except Exception as e:
        print(f"Error accessing sandbox: {e}")


def terminate_sandbox(sandbox_id: str):
    """Terminate a sandbox."""
    try:
        sb = modal.Sandbox.from_id(sandbox_id)
        sb.terminate()
        print(f"Terminated sandbox: {sandbox_id}")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Monitor Ralph Wiggum sandboxes")
    parser.add_argument("--list", action="store_true", help="List all sandboxes")
    parser.add_argument("--logs", type=str, help="Get logs for sandbox ID")
    parser.add_argument("--kill", type=str, help="Terminate sandbox by ID")

    args = parser.parse_args()

    if args.list:
        list_sandboxes()
    elif args.logs:
        get_sandbox_logs(args.logs)
    elif args.kill:
        terminate_sandbox(args.kill)
    else:
        parser.print_help()

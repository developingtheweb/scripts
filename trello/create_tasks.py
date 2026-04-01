#!/usr/bin/env python3
"""
Create Chat Tasks from Trello Import
======================================

Reads the imported Trello cards and outputs them in a format
that can be used to create tasks in Claude Code chat.

Usage:
    python create_tasks.py              # Show tasks to create
    python create_tasks.py --summary    # Show summary only
"""

import sys
import json
from pathlib import Path


def format_task_content(card: dict) -> str:
    """Format card into task content."""
    name = card['name']
    # Remove emojis and severity prefixes
    name = name.replace('🔴', '').replace('🟠', '').replace('🟡', '').replace('🔵', '')
    name = name.replace('CRITICAL:', '').replace('HIGH:', '').replace('MEDIUM:', '').replace('LOW:', '')
    return name.strip()


def format_task_active_form(card: dict) -> str:
    """Format card into active form."""
    name = format_task_content(card)
    if len(name) > 40:
        return f"Working on: {name[:37]}..."
    return f"Working on: {name}"


def load_mapping():
    """Load task mapping."""
    mapping_file = Path(__file__).parent / 'task_mapping.json'
    if not mapping_file.exists():
        raise FileNotFoundError(
            "No task mapping found. Run 'python import_from_trello.py' first."
        )
    return json.loads(mapping_file.read_text())


def main():
    """Main execution."""
    try:
        mapping = load_mapping()
    except FileNotFoundError as e:
        print(f"❌ {e}")
        sys.exit(1)

    show_summary = '--summary' in sys.argv

    if show_summary:
        # Just show summary
        severity_counts = {}
        for info in mapping.values():
            sev = info['severity']
            severity_counts[sev] = severity_counts.get(sev, 0) + 1

        print(f"Found {len(mapping)} tasks to create:\n")
        for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
            if severity in severity_counts:
                emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}[severity]
                print(f"  {emoji} {severity}: {severity_counts[severity]}")
    else:
        # Show full task list
        print("\n" + "=" * 70)
        print("TASKS TO CREATE IN CHAT")
        print("=" * 70)

        for task_idx in sorted(mapping.keys(), key=int):
            card_info = mapping[task_idx]
            severity = card_info.get('severity', 'UNKNOWN')
            emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}.get(severity, '⚪')

            print(f"\n[{task_idx}] {emoji} {card_info['card_name']}")
            if card_info.get('labels'):
                print(f"     Labels: {', '.join(card_info['labels'])}")

        print("\n" + "=" * 70)
        print(f"Total: {len(mapping)} tasks")
        print("=" * 70)

        print("\n📋 Copy this information to tell Claude:")
        print("─" * 70)
        print(f"Create {len(mapping)} tasks from the Trello import:")
        print()
        for task_idx in sorted(mapping.keys(), key=int):
            card_info = mapping[task_idx]
            print(f"{task_idx}. {card_info['card_name']}")
        print("─" * 70)


if __name__ == '__main__':
    main()

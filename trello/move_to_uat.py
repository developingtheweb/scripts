#!/usr/bin/env python3
"""
Move Trello Card to UAT
========================

Moves a completed task's corresponding Trello card from "To Do" to "UAT" list.
Optionally adds deployment/testing notes.

Usage:
    python move_to_uat.py <task_index>                    # Move task N to UAT
    python move_to_uat.py <task_index> --notes "text"     # Move with deployment notes
    python move_to_uat.py <task_index> --notes-file FILE  # Move with notes from file
    python move_to_uat.py --show-mapping                  # Show current task mapping
    python move_to_uat.py --list-boards                   # Show all lists on board
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, Optional
from dotenv import load_dotenv
import requests


class TrelloMover:
    """Move Trello cards between lists."""

    def __init__(self, api_key: str, token: str, board_id: str):
        self.api_key = api_key
        self.token = token
        self.board_id = board_id
        self.base_url = "https://api.trello.com/1"

    def _request(self, method: str, endpoint: str, params: Dict = None) -> Dict:
        """Make API request."""
        url = f"{self.base_url}{endpoint}"
        request_params = {'key': self.api_key, 'token': self.token}
        if params:
            request_params.update(params)

        try:
            if method == 'GET':
                response = requests.get(url, params=request_params)
            elif method == 'PUT':
                response = requests.put(url, params=request_params)
            elif method == 'POST':
                response = requests.post(url, params=request_params)
            else:
                raise ValueError(f"Unsupported method: {method}")

            response.raise_for_status()
            return response.json()

        except requests.exceptions.HTTPError as e:
            print(f"❌ API Error: {e}")
            raise

    def get_board_lists(self):
        """Get all lists on the board."""
        return self._request('GET', f'/boards/{self.board_id}/lists')

    def get_list_id_by_name(self, list_name: str) -> Optional[str]:
        """Get list ID by name."""
        lists = self.get_board_lists()
        for lst in lists:
            if lst['name'] == list_name:
                return lst['id']
        return None

    def move_card_to_list(self, card_id: str, list_id: str) -> Dict:
        """Move a card to a specific list."""
        return self._request(
            'PUT',
            f'/cards/{card_id}',
            params={'idList': list_id}
        )

    def get_card_info(self, card_id: str) -> Dict:
        """Get card information."""
        return self._request(
            'GET',
            f'/cards/{card_id}',
            params={'fields': 'id,name,url,idList'}
        )

    def add_comment(self, card_id: str, comment_text: str) -> Dict:
        """Add a comment to a card."""
        return self._request(
            'POST',
            f'/cards/{card_id}/actions/comments',
            params={'text': comment_text}
        )


class TaskMapping:
    """Manage task to card mapping."""

    def __init__(self, mapping_file: Path):
        self.mapping_file = mapping_file

    def load(self) -> Dict:
        """Load mapping from file."""
        if not self.mapping_file.exists():
            raise FileNotFoundError(
                f"Mapping file not found: {self.mapping_file}\n"
                "Run 'python import_from_trello.py' first to create the mapping."
            )
        return json.loads(self.mapping_file.read_text())

    def get_card_info(self, task_index: int) -> Optional[Dict]:
        """Get card info for a task index."""
        mapping = self.load()
        return mapping.get(str(task_index))

    def update_card_info(self, task_index: int, updates: Dict):
        """Update card info in mapping."""
        mapping = self.load()
        if str(task_index) in mapping:
            mapping[str(task_index)].update(updates)
            self.mapping_file.write_text(json.dumps(mapping, indent=2))


def show_mapping(mapping_file: Path):
    """Display current task mapping."""
    task_mapping = TaskMapping(mapping_file)
    try:
        mapping = task_mapping.load()
    except FileNotFoundError as e:
        print(str(e))
        return

    print("\n" + "=" * 70)
    print("TASK TO TRELLO CARD MAPPING")
    print("=" * 70)

    for task_idx in sorted(mapping.keys(), key=int):
        card_info = mapping[task_idx]
        severity = card_info.get('severity', 'UNKNOWN')
        emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}.get(severity, '⚪')

        print(f"\nTask [{task_idx}] → {emoji} {card_info['card_name']}")
        print(f"  Card ID: {card_info['card_id']}")
        print(f"  Severity: {severity}")
        if card_info.get('labels'):
            print(f"  Labels: {', '.join(card_info['labels'])}")
        if card_info.get('moved_to_uat'):
            print(f"  Status: ✅ Moved to UAT")
        print(f"  URL: {card_info['card_url']}")

    print("\n" + "=" * 70)


def show_lists(mover: TrelloMover):
    """Display all lists on the board."""
    print("\n" + "=" * 70)
    print("TRELLO BOARD LISTS")
    print("=" * 70)

    lists = mover.get_board_lists()
    for lst in lists:
        print(f"\n  {lst['name']}")
        print(f"    ID: {lst['id']}")

    print("\n" + "=" * 70)


def move_to_uat(task_index: int, mover: TrelloMover, task_mapping: TaskMapping,
                deployment_notes: Optional[str] = None):
    """Move a task's card to UAT and optionally add deployment/testing notes."""
    # Get card info from mapping
    card_info = task_mapping.get_card_info(task_index)
    if not card_info:
        print(f"❌ Task {task_index} not found in mapping")
        print("   Run 'python move_to_uat.py --show-mapping' to see available tasks")
        return False

    card_id = card_info['card_id']
    card_name = card_info['card_name']

    # Check if already moved
    if card_info.get('moved_to_uat'):
        print(f"⚠️  Task {task_index} already moved to UAT")
        print(f"   Card: {card_name}")

        # Allow adding notes to already-moved cards
        if deployment_notes:
            print(f"📝 Adding deployment notes to card...")
            try:
                mover.add_comment(card_id, deployment_notes)
                print(f"✅ Deployment notes added!")
            except Exception as e:
                print(f"❌ Failed to add notes: {e}")
                return False

        return True

    # Get UAT list ID
    print(f"🔍 Finding UAT list...")
    uat_list_id = mover.get_list_id_by_name("UAT")
    if not uat_list_id:
        print("❌ Could not find 'UAT' list on board")
        print("   Run 'python move_to_uat.py --list-boards' to see available lists")
        return False

    # Move card
    print(f"📤 Moving card to UAT: {card_name}")
    try:
        mover.move_card_to_list(card_id, uat_list_id)

        # Add deployment notes if provided
        if deployment_notes:
            print(f"📝 Adding deployment notes...")
            mover.add_comment(card_id, deployment_notes)

        # Update mapping
        task_mapping.update_card_info(task_index, {'moved_to_uat': True})

        print(f"✅ Successfully moved to UAT!")
        if deployment_notes:
            print(f"✅ Deployment notes added!")
        print(f"   Card URL: {card_info['card_url']}")
        return True

    except Exception as e:
        print(f"❌ Failed to move card: {e}")
        return False


def main():
    """Main execution."""
    # Load environment
    load_dotenv()

    api_key = os.getenv('TRELLO_API_KEY')
    token = os.getenv('TRELLO_TOKEN')
    board_id = os.getenv('TRELLO_BOARD_ID')

    if not all([api_key, token, board_id]):
        print("❌ Error: Missing Trello credentials in .env file")
        sys.exit(1)

    # Initialize
    mover = TrelloMover(api_key, token, board_id)
    mapping_file = Path(__file__).parent / 'task_mapping.json'
    task_mapping = TaskMapping(mapping_file)

    # Parse arguments
    if len(sys.argv) < 2:
        print("""
Usage:
  python move_to_uat.py <task_index>                    # Move task N to UAT
  python move_to_uat.py <task_index> --notes "text"     # Move with deployment notes
  python move_to_uat.py <task_index> --notes-file FILE  # Move with notes from file
  python move_to_uat.py --show-mapping                  # Show current task mapping
  python move_to_uat.py --list-boards                   # Show all lists on board

Examples:
  python move_to_uat.py 0                               # Move task 0 to UAT
  python move_to_uat.py 0 --notes "Update .env files"   # Move with inline notes
  python move_to_uat.py 0 --notes-file notes.md         # Move with notes from file
  python move_to_uat.py --show-mapping                  # View all tasks
        """)
        sys.exit(1)

    command = sys.argv[1]

    # Handle commands
    if command == '--show-mapping':
        show_mapping(mapping_file)
    elif command == '--list-boards':
        show_lists(mover)
    else:
        # Assume it's a task index
        try:
            task_index = int(command)

            # Check for deployment notes
            deployment_notes = None

            if '--notes' in sys.argv:
                notes_idx = sys.argv.index('--notes')
                if notes_idx + 1 < len(sys.argv):
                    deployment_notes = sys.argv[notes_idx + 1]
                else:
                    print("❌ --notes requires a text argument")
                    sys.exit(1)

            elif '--notes-file' in sys.argv:
                file_idx = sys.argv.index('--notes-file')
                if file_idx + 1 < len(sys.argv):
                    notes_file_path = Path(sys.argv[file_idx + 1])
                    if not notes_file_path.exists():
                        print(f"❌ Notes file not found: {notes_file_path}")
                        sys.exit(1)
                    deployment_notes = notes_file_path.read_text()
                else:
                    print("❌ --notes-file requires a file path argument")
                    sys.exit(1)

            success = move_to_uat(task_index, mover, task_mapping, deployment_notes)
            sys.exit(0 if success else 1)
        except ValueError:
            print(f"❌ Invalid task index: {command}")
            print("   Task index must be a number")
            sys.exit(1)


if __name__ == '__main__':
    main()

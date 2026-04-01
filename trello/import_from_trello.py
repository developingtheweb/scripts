#!/usr/bin/env python3
"""
Import Trello Cards to Chat Tasks
===================================

Pulls tickets from Trello board "To Do" list and creates a mapping
for managing them as tasks in Claude Code chat.

Usage:
    python import_from_trello.py           # Import cards and display
    python import_from_trello.py --json    # Output as JSON for processing
"""

import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Optional
from dotenv import load_dotenv
import requests


class TrelloImporter:
    """Import Trello cards from To Do list."""

    def __init__(self, api_key: str, token: str, board_id: str):
        self.api_key = api_key
        self.token = token
        self.board_id = board_id
        self.base_url = "https://api.trello.com/1"
        self.session = requests.Session()

    def _request(self, method: str, endpoint: str, params: Dict = None) -> Dict:
        """Make API request."""
        url = f"{self.base_url}{endpoint}"
        request_params = {'key': self.api_key, 'token': self.token}
        if params:
            request_params.update(params)

        try:
            if method == 'GET':
                response = self.session.get(url, params=request_params)
            elif method == 'PUT':
                response = self.session.put(url, params=request_params)
            else:
                raise ValueError(f"Unsupported method: {method}")

            response.raise_for_status()
            return response.json()

        except requests.exceptions.HTTPError as e:
            print(f"❌ API Error: {e}")
            raise
        except Exception as e:
            print(f"❌ Request failed: {e}")
            raise

    def get_board_lists(self) -> List[Dict]:
        """Get all lists on the board."""
        return self._request('GET', f'/boards/{self.board_id}/lists')

    def get_list_by_name(self, list_name: str) -> Optional[Dict]:
        """Get list by name."""
        lists = self.get_board_lists()
        for lst in lists:
            if lst['name'] == list_name:
                return lst
        return None

    def get_cards_in_list(self, list_id: str) -> List[Dict]:
        """Get all cards from a list."""
        return self._request(
            'GET',
            f'/lists/{list_id}/cards',
            params={
                'fields': 'id,name,desc,idList,url,labels,due,idChecklists',
                'checklists': 'all'
            }
        )

    def get_card_checklists(self, card_id: str) -> List[Dict]:
        """Get checklists for a card."""
        return self._request('GET', f'/cards/{card_id}/checklists')

    def import_todo_cards(self) -> List[Dict]:
        """Import all cards from To Do list."""
        # Find To Do list
        todo_list = self.get_list_by_name("To Do")
        if not todo_list:
            raise Exception("Could not find 'To Do' list on board")

        # Get all cards
        cards = self.get_cards_in_list(todo_list['id'])

        # Enrich cards with checklists
        enriched_cards = []
        for card in cards:
            checklists = self.get_card_checklists(card['id'])
            card['checklists'] = checklists
            enriched_cards.append(card)

        return enriched_cards

    def move_card_to_list(self, card_id: str, list_name: str) -> Dict:
        """Move a card to a different list by name."""
        target_list = self.get_list_by_name(list_name)
        if not target_list:
            raise Exception(f"Could not find list '{list_name}' on board")

        return self._request(
            'PUT',
            f'/cards/{card_id}',
            params={'idList': target_list['id']}
        )


class TaskMapping:
    """Manage mapping between Trello cards and chat tasks."""

    def __init__(self, mapping_file: Path):
        self.mapping_file = mapping_file

    def load(self) -> Dict:
        """Load existing mapping."""
        if self.mapping_file.exists():
            return json.loads(self.mapping_file.read_text())
        return {}

    def save(self, mapping: Dict):
        """Save mapping to file."""
        self.mapping_file.write_text(json.dumps(mapping, indent=2))

    def create_from_cards(self, cards: List[Dict]) -> Dict:
        """Create mapping from imported cards."""
        mapping = {}
        for idx, card in enumerate(cards):
            mapping[str(idx)] = {
                'card_id': card['id'],
                'card_name': card['name'],
                'card_url': card['url'],
                'card_desc': card.get('desc', ''),
                'severity': self._extract_severity(card),
                'labels': [label['name'] for label in card.get('labels', [])],
                'has_checklists': len(card.get('checklists', [])) > 0,
                'checklists': card.get('checklists', [])
            }
        return mapping

    def _extract_severity(self, card: Dict) -> str:
        """Extract severity from card name or labels."""
        name = card['name']
        if '🔴' in name or 'CRITICAL' in name.upper():
            return 'CRITICAL'
        elif '🟠' in name or 'HIGH' in name.upper():
            return 'HIGH'
        elif '🟡' in name or 'MEDIUM' in name.upper():
            return 'MEDIUM'
        elif '🔵' in name or 'LOW' in name.upper():
            return 'LOW'
        return 'UNKNOWN'

    def get_card_info(self, task_index: int) -> Optional[Dict]:
        """Get card info for a task index."""
        mapping = self.load()
        return mapping.get(str(task_index))


def format_card_for_display(idx: int, card: Dict, mapping_info: Dict):
    """Format a card for display."""
    severity = mapping_info['severity']
    emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}.get(severity, '⚪')

    print(f"\n[{idx}] {emoji} {card['name']}")

    if card.get('labels'):
        labels = [label['name'] for label in card['labels']]
        print(f"    Labels: {', '.join(labels)}")

    if card.get('desc'):
        desc_preview = card['desc'][:100] + "..." if len(card['desc']) > 100 else card['desc']
        print(f"    Description: {desc_preview}")

    if card.get('due'):
        print(f"    Due: {card['due']}")

    if card.get('checklists'):
        checklist_count = len(card['checklists'])
        total_items = sum(len(cl['checkItems']) for cl in card['checklists'])
        completed_items = sum(
            len([item for item in cl['checkItems'] if item['state'] == 'complete'])
            for cl in card['checklists']
        )
        print(f"    Checklists: {checklist_count} ({completed_items}/{total_items} items completed)")

    print(f"    URL: {card['url']}")


def format_task_content(card: Dict) -> str:
    """Format a card into task content string."""
    # Remove emoji and severity prefix for cleaner task names
    name = card['name']
    name = name.replace('🔴', '').replace('🟠', '').replace('🟡', '').replace('🔵', '')
    name = name.replace('CRITICAL:', '').replace('HIGH:', '').replace('MEDIUM:', '').replace('LOW:', '')
    return name.strip()


def format_task_active_form(card: Dict) -> str:
    """Format a card into task active form string."""
    name = format_task_content(card)
    if len(name) > 40:
        return f"Working on: {name[:37]}..."
    return f"Working on: {name}"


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

    # Check for JSON output flag
    json_output = '--json' in sys.argv

    # Initialize importer
    importer = TrelloImporter(api_key, token, board_id)
    mapping_file = Path(__file__).parent / 'task_mapping.json'
    task_mapping = TaskMapping(mapping_file)

    try:
        print("📥 Importing cards from Trello 'To Do' list...")
        cards = importer.import_todo_cards()
        print(f"✅ Found {len(cards)} cards\n")

        if not cards:
            print("⚠️  No cards found in 'To Do' list")
            sys.exit(0)

        # Create and save mapping
        mapping = task_mapping.create_from_cards(cards)
        task_mapping.save(mapping)
        print(f"💾 Saved mapping to {mapping_file}")

        # Auto-export tasks to markdown
        import subprocess
        export_script = Path(__file__).parent / 'export_tasks.py'
        if export_script.exists():
            try:
                subprocess.run([sys.executable, str(export_script)], check=True, capture_output=True)
                print(f"📝 Exported tasks to IMPORTED_TASKS.md")
            except:
                pass  # Silent fail, not critical
        print()

        if json_output:
            # Output JSON for programmatic use
            output = {
                'cards': cards,
                'mapping': mapping,
                'tasks': [
                    {
                        'content': format_task_content(card),
                        'activeForm': format_task_active_form(card),
                        'status': 'pending'
                    }
                    for card in cards
                ]
            }
            print(json.dumps(output, indent=2))
        else:
            # Display for human reading
            print("=" * 70)
            print("IMPORTED CARDS")
            print("=" * 70)

            for idx, card in enumerate(cards):
                format_card_for_display(idx, card, mapping[str(idx)])

            print("\n" + "=" * 70)
            print(f"Total: {len(cards)} cards")
            print("=" * 70)

            # Summary by severity
            severity_counts = {}
            for info in mapping.values():
                sev = info['severity']
                severity_counts[sev] = severity_counts.get(sev, 0) + 1

            print("\n📊 Breakdown by Severity:")
            for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
                if severity in severity_counts:
                    emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}[severity]
                    print(f"   {emoji} {severity}: {severity_counts[severity]}")

            print(f"\n💡 Next steps:")
            print(f"   1. Ask Claude to create tasks from the imported cards")
            print(f"   2. Work on tasks in the chat")
            print(f"   3. Use move_to_uat.py to move completed tasks to UAT")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

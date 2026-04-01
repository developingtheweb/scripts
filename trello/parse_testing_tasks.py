#!/usr/bin/env python3
"""
Testing Strategy to Trello Cards Importer
==========================================

Parses testing strategy markdown document and creates Trello cards with:
- Test phase information
- Feature testing requirements
- Implementation details
- Priority levels

Usage:
    python parse_testing_tasks.py [--dry-run]
"""

import os
import re
import sys
import time
import json
from pathlib import Path
from typing import List, Dict, Optional
from dotenv import load_dotenv
import requests


class TestingStrategyParser:
    """Parses testing strategy markdown document to extract testing tasks."""

    def __init__(self, strategy_doc_path: str):
        self.strategy_doc_path = Path(strategy_doc_path)

    def parse_all(self) -> List[Dict]:
        """Parse testing strategy document and return list of tasks."""
        tasks = []

        try:
            content = self.strategy_doc_path.read_text(encoding='utf-8')
        except Exception as e:
            print(f"⚠️  Warning: Could not read {self.strategy_doc_path}: {e}")
            return tasks

        # Extract phase-based tasks
        tasks.extend(self._parse_phases(content))

        # Extract feature testing tasks
        tasks.extend(self._parse_feature_tests(content))

        return tasks

    def _parse_phases(self, content: str) -> List[Dict]:
        """Parse implementation phases into tasks."""
        tasks = []

        # Find Implementation Phases section
        phases_match = re.search(
            r'## Implementation Phases\s*\n(.*?)(?=\n## |$)',
            content,
            re.DOTALL
        )

        if not phases_match:
            return tasks

        phases_content = phases_match.group(1)

        # Split into individual phases by ### headers
        phase_sections = re.split(r'\n### (Phase \d+:.*?)\n', phases_content)

        for i in range(1, len(phase_sections), 2):
            if i + 1 < len(phase_sections):
                phase_title = phase_sections[i]
                phase_content = phase_sections[i + 1]

                task = self._parse_phase_task(phase_title, phase_content)
                if task:
                    tasks.append(task)

        return tasks

    def _parse_phase_task(self, title: str, content: str) -> Optional[Dict]:
        """Parse a single phase into a task."""
        # Extract phase number and name
        phase_match = re.match(r'Phase (\d+): (.+?)\s*\(([^)]+)\)', title)
        if not phase_match:
            return None

        phase_num = phase_match.group(1)
        phase_name = phase_match.group(2)
        phase_timeline = phase_match.group(3)

        # Extract goal
        goal_match = re.search(r'\*\*Goal:\*\*\s*(.+)', content)
        goal = goal_match.group(1).strip() if goal_match else ''

        # Extract tasks
        tasks_section = re.search(r'#### Tasks\s*\n(.*?)(?=####|$)', content, re.DOTALL)
        task_items = []
        if tasks_section:
            # Find numbered list items
            task_items = re.findall(r'\d+\.\s+\*\*([^*]+)\*\*', tasks_section.group(1))

        # Extract deliverables
        deliverables_section = re.search(r'#### Deliverables\s*\n(.*?)(?=---|$)', content, re.DOTALL)
        deliverables = []
        if deliverables_section:
            deliverables = re.findall(r'-\s*✅\s*(.+)', deliverables_section.group(1))

        # Determine priority based on phase number
        priority_map = {
            '1': 'P0',  # Foundation
            '2': 'P0',  # Core Flight Management
            '3': 'P1',  # Client & User Management
            '4': 'P1',  # Operator Ecosystem
            '5': 'P2',  # Supporting Features
            '6': 'P2',  # Quality & Optimization
        }
        priority = priority_map.get(phase_num, 'P2')

        return {
            'title': f"Phase {phase_num}: {phase_name}",
            'priority': priority,
            'type': 'PHASE',
            'phase_number': phase_num,
            'timeline': phase_timeline,
            'goal': goal,
            'tasks': task_items,
            'deliverables': deliverables,
            'component': 'Testing',
        }

    def _parse_feature_tests(self, content: str) -> List[Dict]:
        """Parse feature testing sections into tasks - ONE CARD PER TEST FILE."""
        tasks = []

        # Find all feature testing sections (## 1., ## 2., etc.)
        feature_sections = re.findall(
            r'\n## (\d+)\.\s+(.+?)\(([^)]+)\)\s*\n(.*?)(?=\n## \d+\.|$)',
            content,
            re.DOTALL
        )

        for section_num, feature_name, priority, section_content in feature_sections:
            # Skip if this is not a feature section (e.g., "Implementation Phases")
            if not re.match(r'P\d+', priority.strip()):
                continue

            # Parse this feature and create one card per test file
            feature_tasks = self._parse_feature_test_files(
                section_num,
                feature_name.strip(),
                priority.strip(),
                section_content
            )
            tasks.extend(feature_tasks)

        return tasks

    def _parse_feature_test_files(
        self,
        section_num: str,
        feature_name: str,
        priority: str,
        content: str
    ) -> List[Dict]:
        """Parse a feature and create ONE CARD PER TEST FILE."""
        tasks = []

        # Extract components/files for reference
        components = []
        components_match = re.search(r'### Components/Files\s*\n(.*?)(?=###|$)', content, re.DOTALL)
        if components_match:
            components = re.findall(r'-\s*`([^`]+)`', components_match.group(1))

        # Parse ALL Unit Tests sections - use findall to get all matches
        unit_matches = re.findall(r'### Unit Tests[^\n]*\(`([^`]+)`\)\s*\n```typescript\s*\n(.*?)\n```', content, re.DOTALL)
        for test_file, test_content in unit_matches:
            # Find all describe blocks in this file
            describe_blocks = re.findall(r"describe\('([^']+)'[^{]*\{(.*?)(?=\ndescribe\(|$)", test_content, re.DOTALL)
            if not describe_blocks:
                describe_blocks = re.findall(r'describe\("([^"]+)"[^{]*\{(.*?)(?=\ndescribe\(|$)', test_content, re.DOTALL)

            for describe_name, describe_content in describe_blocks:
                # Extract all test cases in this describe block
                tests = re.findall(r"test\('([^']+)'", describe_content)
                if not tests:
                    tests = re.findall(r'test\("([^"]+)"', describe_content)

                if tests:
                    tasks.append({
                        'title': f"{feature_name} - Unit: {describe_name}",
                        'priority': priority,
                        'type': 'TEST_FILE',
                        'test_type': 'UNIT',
                        'feature_number': section_num,
                        'feature_name': feature_name,
                        'test_file': test_file,
                        'describe_block': describe_name,
                        'tests': tests,
                        'components': components[:5],
                        'component': 'Testing',
                    })

        # Parse ALL Integration Tests sections - use findall to get all matches
        integration_matches = re.findall(r'### Integration Tests[^\n]*\(`([^`]+)`\)\s*\n```typescript\s*\n(.*?)\n```', content, re.DOTALL)
        for test_file, test_content in integration_matches:
            # Find all describe blocks
            describe_blocks = re.findall(r"describe\('([^']+)'[^{]*\{(.*?)(?=\ndescribe\(|$)", test_content, re.DOTALL)
            if not describe_blocks:
                describe_blocks = re.findall(r'describe\("([^"]+)"[^{]*\{(.*?)(?=\ndescribe\(|$)', test_content, re.DOTALL)

            for describe_name, describe_content in describe_blocks:
                tests = re.findall(r"test\('([^']+)'", describe_content)
                if not tests:
                    tests = re.findall(r'test\("([^"]+)"', describe_content)

                if tests:
                    tasks.append({
                        'title': f"{feature_name} - Integration: {describe_name}",
                        'priority': priority,
                        'type': 'TEST_FILE',
                        'test_type': 'INTEGRATION',
                        'feature_number': section_num,
                        'feature_name': feature_name,
                        'test_file': test_file,
                        'describe_block': describe_name,
                        'tests': tests,
                        'components': components[:5],
                        'component': 'Testing',
                    })

        # Parse ALL E2E Tests sections - use findall to get all matches
        e2e_matches = re.findall(r'### E2E Tests[^\n]*\(`([^`]+)`\)\s*\n```typescript\s*\n(.*?)\n```', content, re.DOTALL)
        for test_file, test_content in e2e_matches:
            # Extract all test cases (E2E usually in one test.describe block)
            tests = re.findall(r"test\('([^']+)'", test_content)
            if not tests:
                tests = re.findall(r'test\("([^"]+)"', test_content)

            if tests:
                tasks.append({
                    'title': f"{feature_name} - E2E Tests",
                    'priority': priority,
                    'type': 'TEST_FILE',
                    'test_type': 'E2E',
                    'feature_number': section_num,
                    'feature_name': feature_name,
                    'test_file': test_file,
                    'describe_block': 'E2E',
                    'tests': tests,
                    'components': components[:5],
                    'component': 'Testing',
                })

        # If no structured tests found, fall back to the old method
        if not tasks:
            old_task = self._parse_feature_task(section_num, feature_name, priority, content)
            if old_task:
                return [old_task]

        return tasks

    def _parse_feature_task(
        self,
        section_num: str,
        feature_name: str,
        priority: str,
        content: str
    ) -> Optional[Dict]:
        """Parse a single feature testing section into a task."""

        # Extract components/files
        components = []
        components_match = re.search(r'### Components/Files\s*\n(.*?)(?=###|$)', content, re.DOTALL)
        if components_match:
            components = re.findall(r'-\s*`([^`]+)`', components_match.group(1))

        # Extract unit test info
        unit_tests = []
        unit_match = re.search(r'### Unit Tests[^\n]*\n(.*?)(?=###|$)', content, re.DOTALL)
        if unit_match:
            unit_tests = re.findall(r"test\('([^']+)'", unit_match.group(1))
            if not unit_tests:
                unit_tests = re.findall(r'test\("([^"]+)"', unit_match.group(1))

        # Extract integration test info
        integration_tests = []
        integration_match = re.search(r'### Integration Tests[^\n]*\n(.*?)(?=###|$)', content, re.DOTALL)
        if integration_match:
            integration_tests = re.findall(r"test\('([^']+)'", integration_match.group(1))
            if not integration_tests:
                integration_tests = re.findall(r'test\("([^"]+)"', integration_match.group(1))

        # Extract E2E test info
        e2e_tests = []
        e2e_match = re.search(r'### E2E Tests[^\n]*\n(.*?)(?=###|$)', content, re.DOTALL)
        if e2e_match:
            e2e_tests = re.findall(r"test\('([^']+)'", e2e_match.group(1))
            if not e2e_tests:
                e2e_tests = re.findall(r'test\("([^"]+)"', e2e_match.group(1))

        # Extract implementation files
        impl_files = []
        impl_match = re.search(r'\*\*Implementation Files:\*\*\s*\n(.*?)(?=---|$)', content, re.DOTALL)
        if impl_match:
            impl_files = re.findall(r'-\s*`([^`]+)`', impl_match.group(1))

        # Extract test cases (for condensed sections)
        test_cases = []
        test_cases_match = re.search(r'### Test Cases\s*\n(.*?)(?=###|\*\*Implementation|$)', content, re.DOTALL)
        if test_cases_match:
            test_cases = re.findall(r'-\s*(.+)', test_cases_match.group(1))

        return {
            'title': f"{feature_name}",
            'priority': priority,
            'type': 'FEATURE',
            'feature_number': section_num,
            'components': components[:10],  # Limit to 10
            'unit_tests': unit_tests[:10],
            'integration_tests': integration_tests[:10],
            'e2e_tests': e2e_tests[:10],
            'implementation_files': impl_files[:10],
            'test_cases': test_cases[:10],
            'component': 'Testing',
        }


class TrelloClient:
    """Trello API client for creating cards and managing labels."""

    def __init__(self, api_key: str, token: str):
        self.api_key = api_key
        self.token = token
        self.base_url = "https://api.trello.com/1"
        self.session = requests.Session()

    def _request(self, method: str, endpoint: str, params: Dict = None, json_data: Dict = None, max_retries: int = 3) -> Dict:
        """Make API request with retry logic."""
        url = f"{self.base_url}{endpoint}"

        # Add auth params (key + token)
        request_params = {'key': self.api_key, 'token': self.token}
        if params:
            request_params.update(params)

        for attempt in range(max_retries):
            try:
                if method == 'GET':
                    response = self.session.get(url, params=request_params)
                elif method == 'POST':
                    response = self.session.post(url, params=request_params, json=json_data)
                elif method == 'PUT':
                    response = self.session.put(url, params=request_params, json=json_data)
                else:
                    raise ValueError(f"Unsupported method: {method}")

                response.raise_for_status()
                return response.json()

            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 429:  # Rate limit
                    wait_time = 2 ** attempt
                    print(f"⏳ Rate limited, waiting {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    print(f"❌ API Error: {e}")
                    if attempt == max_retries - 1:
                        raise
            except Exception as e:
                print(f"❌ Request failed: {e}")
                if attempt == max_retries - 1:
                    raise

        raise Exception(f"Failed after {max_retries} retries")

    def get_list_by_name(self, board_id: str, list_name: str) -> Optional[str]:
        """Get list ID by name from board."""
        lists = self._request('GET', f'/boards/{board_id}/lists')
        for lst in lists:
            if lst['name'] == list_name:
                return lst['id']
        return None

    def ensure_labels(self, board_id: str, label_configs: Dict) -> Dict[str, str]:
        """Create or get labels, returns mapping of label name to ID."""
        existing_labels = self._request('GET', f'/boards/{board_id}/labels')
        label_map = {}

        for label_key, config in label_configs.items():
            # Check if label already exists
            existing = next((l for l in existing_labels if l['name'] == config['name']), None)

            if existing:
                label_map[label_key] = existing['id']
            else:
                # Create new label on the board
                new_label = self._request('POST', f'/boards/{board_id}/labels', params={
                    'name': config['name'],
                    'color': config['color']
                })
                label_map[label_key] = new_label['id']

        return label_map

    def create_card(self, list_id: str, task: Dict, position: int) -> Dict:
        """Create a Trello card from a task."""
        # Build card title with emoji
        priority_emoji = {
            'P0': '🔴',
            'P1': '🟠',
            'P2': '🟡',
            'P3': '🔵'
        }
        emoji = priority_emoji.get(task['priority'], '⚪')

        if task['type'] == 'PHASE':
            title = f"{emoji} {task['priority']}: {task['title']}"
        else:
            title = f"{emoji} {task['priority']}: {task['title']}"

        # Build comprehensive description
        description = self._build_card_description(task)

        # Rate limiting - conservative 0.15s = ~6-7 cards/second
        time.sleep(0.15)

        # Create card
        card = self._request('POST', '/cards', params={
            'name': title,
            'desc': description,
            'idList': list_id,
            'pos': position
        })

        return card

    def _build_card_description(self, task: Dict) -> str:
        """Build rich markdown description for card."""
        desc_parts = []

        # Header with metadata
        desc_parts.append(f"# {task['title']}\n")
        desc_parts.append(f"**Priority:** {task['priority']}")
        desc_parts.append(f"**Type:** {task['type']}")

        if task['type'] == 'PHASE':
            desc_parts.append(f"**Timeline:** {task.get('timeline', 'TBD')}")
            desc_parts.append(f"**Phase:** {task.get('phase_number', 'N/A')}")
        elif task['type'] == 'TEST_FILE':
            desc_parts.append(f"**Test Type:** {task.get('test_type', 'N/A')}")
            desc_parts.append(f"**Feature:** {task.get('feature_name', 'N/A')}")
            desc_parts.append(f"**Test File:** `{task.get('test_file', 'N/A')}`")
            desc_parts.append(f"**Describe Block:** `{task.get('describe_block', 'N/A')}`")
        else:
            desc_parts.append(f"**Feature #:** {task.get('feature_number', 'N/A')}")

        desc_parts.append("\n---\n")

        # Goal (for phases)
        if task['type'] == 'PHASE' and task.get('goal'):
            desc_parts.append("## 🎯 Goal\n")
            desc_parts.append(task['goal'])
            desc_parts.append("\n---\n")

        # Components/Files (for features)
        if task['type'] == 'FEATURE' and task.get('components'):
            desc_parts.append("## 📁 Components/Files\n")
            for comp in task['components']:
                desc_parts.append(f"- `{comp}`")
            desc_parts.append("\n---\n")

        # Tasks (for phases)
        if task['type'] == 'PHASE' and task.get('tasks'):
            desc_parts.append("## ✅ Tasks\n")
            for t in task['tasks']:
                desc_parts.append(f"- [ ] {t}")
            desc_parts.append("\n---\n")

        # Test Cases (for TEST_FILE type - the new granular cards)
        if task['type'] == 'TEST_FILE' and task.get('tests'):
            test_type_emoji = {
                'UNIT': '🧪',
                'INTEGRATION': '🔗',
                'E2E': '🌐'
            }
            emoji = test_type_emoji.get(task.get('test_type', ''), '✅')
            desc_parts.append(f"## {emoji} Test Cases\n")
            for test in task['tests']:
                desc_parts.append(f"- [ ] {test}")
            desc_parts.append("\n---\n")

        # Unit Tests (for old FEATURE type - backward compatibility)
        if task.get('unit_tests'):
            desc_parts.append("## 🧪 Unit Tests\n")
            for test in task['unit_tests']:
                desc_parts.append(f"- [ ] {test}")
            desc_parts.append("\n---\n")

        # Integration Tests (for old FEATURE type - backward compatibility)
        if task.get('integration_tests'):
            desc_parts.append("## 🔗 Integration Tests\n")
            for test in task['integration_tests']:
                desc_parts.append(f"- [ ] {test}")
            desc_parts.append("\n---\n")

        # E2E Tests (for old FEATURE type - backward compatibility)
        if task.get('e2e_tests'):
            desc_parts.append("## 🌐 E2E Tests\n")
            for test in task['e2e_tests']:
                desc_parts.append(f"- [ ] {test}")
            desc_parts.append("\n---\n")

        # Test Cases (for condensed features)
        if task.get('test_cases'):
            desc_parts.append("## 📝 Test Cases\n")
            for case in task['test_cases']:
                desc_parts.append(f"- [ ] {case}")
            desc_parts.append("\n---\n")

        # Implementation Files (for features)
        if task.get('implementation_files'):
            desc_parts.append("## 📂 Implementation Files\n")
            for file in task['implementation_files']:
                desc_parts.append(f"- `{file}`")
            desc_parts.append("\n---\n")

        # Deliverables (for phases)
        if task['type'] == 'PHASE' and task.get('deliverables'):
            desc_parts.append("## 🎁 Deliverables\n")
            for deliverable in task['deliverables']:
                desc_parts.append(f"- ✅ {deliverable}")
            desc_parts.append("\n---\n")

        # Add documentation link
        desc_parts.append("## 📖 Documentation\n")
        desc_parts.append("See [Testing Strategy Document](../../docs/TESTING-STRATEGY.md) for full details")

        return '\n'.join(desc_parts)

    def add_label_to_card(self, card_id: str, label_id: str):
        """Add a label to a card."""
        self._request('POST', f'/cards/{card_id}/idLabels', params={'value': label_id})


def main():
    """Main execution function."""
    # Load environment variables
    load_dotenv()

    # Testing-specific configuration
    testing_config = {
        'todo_list_name': 'To Do',
        'priority_order': ['P0', 'P1', 'P2', 'P3'],
        'labels': {
            'P0': {'color': 'red', 'name': '🔴 P0 - Critical'},
            'P1': {'color': 'orange', 'name': '🟠 P1 - High'},
            'P2': {'color': 'yellow', 'name': '🟡 P2 - Medium'},
            'P3': {'color': 'blue', 'name': '🔵 P3 - Low'},
            'PHASE': {'color': 'purple', 'name': '📅 Phase'},
            'FEATURE': {'color': 'green', 'name': '✨ Feature'},
            'TEST_FILE': {'color': 'lime', 'name': '📝 Test File'},
            'UNIT': {'color': 'sky', 'name': '🧪 Unit Test'},
            'INTEGRATION': {'color': 'green', 'name': '🔗 Integration Test'},
            'E2E': {'color': 'purple', 'name': '🌐 E2E Test'},
            'TESTING': {'color': 'pink', 'name': '🧪 Testing'},
        }
    }

    # Check for dry run
    dry_run = '--dry-run' in sys.argv

    # Validate required environment variables
    board_id = os.getenv('TRELLO_TESTING_BOARD_ID', 'lc5AuSj1')  # Default to testing board
    api_key = os.getenv('TRELLO_API_KEY')
    token = os.getenv('TRELLO_TOKEN')

    if not all([api_key, token]):
        print("❌ Error: Missing required environment variables")
        print("   Please set: TRELLO_API_KEY, TRELLO_TOKEN")
        print("   Optionally set: TRELLO_TESTING_BOARD_ID (defaults to lc5AuSj1)")
        sys.exit(1)

    # Initialize parser
    strategy_path = Path(__file__).parent.parent.parent / 'docs' / 'TESTING-STRATEGY.md'
    if not strategy_path.exists():
        print(f"❌ Error: Testing strategy document not found at {strategy_path}")
        sys.exit(1)

    parser = TestingStrategyParser(str(strategy_path))

    print("📚 Parsing testing strategy document...")
    tasks = parser.parse_all()
    print(f"✅ Found {len(tasks)} tasks\n")

    if not tasks:
        print("⚠️  No tasks parsed. Check TESTING-STRATEGY.md")
        sys.exit(1)

    # Sort by priority
    priority_order = {p: i for i, p in enumerate(testing_config['priority_order'])}
    tasks.sort(key=lambda t: (
        priority_order.get(t['priority'], 999),
        int(t.get('phase_number', t.get('feature_number', 0)))
    ))

    # Dry run - just show what would be created
    if dry_run:
        print("🔍 DRY RUN MODE - No cards will be created\n")
        priority_counts = {}
        type_counts = {}

        for task in tasks:
            priority = task['priority']
            task_type = task['type']
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
            type_counts[task_type] = type_counts.get(task_type, 0) + 1

            emoji = {'P0': '🔴', 'P1': '🟠', 'P2': '🟡', 'P3': '🔵'}.get(priority, '⚪')
            type_emoji = {'PHASE': '📅', 'FEATURE': '✨', 'TEST_FILE': '📝'}.get(task_type, '📋')

            print(f"{emoji} {type_emoji} {priority} {task_type}: {task['title']}")
            if task['type'] == 'PHASE':
                print(f"   Timeline: {task.get('timeline', 'TBD')}")
                print(f"   Tasks: {len(task.get('tasks', []))}")
            elif task['type'] == 'TEST_FILE':
                test_type_emoji = {'UNIT': '🧪', 'INTEGRATION': '🔗', 'E2E': '🌐'}.get(task.get('test_type', ''), '✅')
                print(f"   {test_type_emoji} Test Type: {task.get('test_type', 'N/A')}")
                print(f"   File: {task.get('test_file', 'N/A')}")
                print(f"   Describe: {task.get('describe_block', 'N/A')}")
                print(f"   Tests: {len(task.get('tests', []))}")
            else:
                print(f"   Components: {len(task.get('components', []))}")
                print(f"   Tests: {len(task.get('unit_tests', []))} unit, {len(task.get('integration_tests', []))} integration, {len(task.get('e2e_tests', []))} e2e")
            print()

        print("\n📊 Summary by Priority:")
        for priority in testing_config['priority_order']:
            count = priority_counts.get(priority, 0)
            if count > 0:
                emoji = {'P0': '🔴', 'P1': '🟠', 'P2': '🟡', 'P3': '🔵'}.get(priority, '⚪')
                print(f"   {emoji} {priority}: {count} tasks")

        print("\n📊 Summary by Type:")
        for task_type, count in type_counts.items():
            emoji = {'PHASE': '📅', 'FEATURE': '✨', 'TEST_FILE': '📝'}.get(task_type, '📋')
            print(f"   {emoji} {task_type}: {count} tasks")

        sys.exit(0)

    # Real run - create cards
    trello = TrelloClient(api_key=api_key, token=token)

    print("🔍 Finding 'To Do' list on board...")
    todo_list_id = trello.get_list_by_name(board_id, testing_config['todo_list_name'])

    if not todo_list_id:
        print(f"❌ Error: Could not find list '{testing_config['todo_list_name']}' on board")
        print(f"   Board URL: https://trello.com/b/{board_id}")
        sys.exit(1)

    print(f"✅ Found list: {testing_config['todo_list_name']}\n")

    print("🏷️  Setting up labels...")
    label_map = trello.ensure_labels(board_id, testing_config['labels'])
    print(f"✅ Configured {len(label_map)} labels\n")

    print(f"📝 Creating {len(tasks)} cards...\n")

    created = 0
    position = 1
    emoji_map = {'P0': '🔴', 'P1': '🟠', 'P2': '🟡', 'P3': '🔵'}

    for task in tasks:
        try:
            # Create card
            card = trello.create_card(todo_list_id, task, position)

            # Add priority label
            if task['priority'] in label_map:
                trello.add_label_to_card(card['id'], label_map[task['priority']])

            # Add type label (PHASE, FEATURE, or TEST_FILE)
            if task['type'] in label_map:
                trello.add_label_to_card(card['id'], label_map[task['type']])

            # Add test_type label for TEST_FILE cards (UNIT, INTEGRATION, E2E)
            if task['type'] == 'TEST_FILE' and task.get('test_type') in label_map:
                trello.add_label_to_card(card['id'], label_map[task['test_type']])

            # Add TESTING label
            if 'TESTING' in label_map:
                trello.add_label_to_card(card['id'], label_map['TESTING'])

            emoji = emoji_map.get(task['priority'], '⚪')
            type_emoji = {'PHASE': '📅', 'FEATURE': '✨', 'TEST_FILE': '📝'}.get(task['type'], '📋')
            print(f"✅ [{created + 1}/{len(tasks)}] {emoji} {type_emoji} {task['priority']}: {task['title']}")

            created += 1
            position += 1

        except Exception as e:
            print(f"❌ Failed to create card: {task['title']}")
            print(f"   Error: {e}")

    # Print summary
    print(f"\n🎉 Successfully created {created} Trello cards!\n")
    print("📊 Breakdown by Priority:")
    priority_counts = {}
    type_counts = {}
    for task in tasks:
        priority_counts[task['priority']] = priority_counts.get(task['priority'], 0) + 1
        type_counts[task['type']] = type_counts.get(task['type'], 0) + 1

    for priority in testing_config['priority_order']:
        count = priority_counts.get(priority, 0)
        if count > 0:
            emoji = emoji_map.get(priority, '⚪')
            print(f"   {emoji} {priority}: {count} tasks")

    print("\n📊 Breakdown by Type:")
    for task_type, count in type_counts.items():
        emoji = {'PHASE': '📅', 'FEATURE': '✨'}.get(task_type, '📋')
        print(f"   {emoji} {task_type}: {count} tasks")

    print(f"\n🔗 View board: https://trello.com/b/{board_id}")


if __name__ == '__main__':
    main()

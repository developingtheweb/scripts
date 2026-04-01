#!/usr/bin/env python3
"""
Security Audit to Trello Cards Importer
========================================

Parses markdown security audit documents and creates Trello cards with:
- Complete vulnerability details
- Code snippets
- Remediation steps
- Testing checklists

Usage:
    python parse_audits.py [--dry-run]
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


class AuditParser:
    """Parses security audit markdown documents to extract vulnerability findings."""

    def __init__(self, audit_docs_path: str):
        self.audit_docs_path = Path(audit_docs_path)

    def parse_all(self) -> List[Dict]:
        """Parse all audit documents and return list of findings."""
        findings = []

        # Parse backend audits (root level)
        backend_docs = list(self.audit_docs_path.glob("*.md"))
        backend_docs = [d for d in backend_docs if not d.name.startswith('FRONTEND')]

        for doc in backend_docs:
            findings.extend(self._parse_document(doc, 'Backend'))

        # Parse frontend audits (frontend subdirectory)
        frontend_dir = self.audit_docs_path / 'frontend'
        if frontend_dir.exists():
            frontend_docs = list(frontend_dir.glob("*.md"))
            for doc in frontend_docs:
                findings.extend(self._parse_document(doc, 'Frontend'))

        return findings

    def _parse_document(self, doc_path: Path, component: str) -> List[Dict]:
        """Parse a single audit document."""
        findings = []

        try:
            content = doc_path.read_text(encoding='utf-8')
        except Exception as e:
            print(f"⚠️  Warning: Could not read {doc_path.name}: {e}")
            return findings

        # Split into sections by ### headers
        sections = re.split(r'\n###\s+', content)

        for section in sections[1:]:  # Skip first section (usually title/overview)
            finding = self._parse_finding(section, doc_path.name, component)
            if finding:
                findings.append(finding)

        return findings

    def _parse_finding(self, section: str, document: str, component: str) -> Optional[Dict]:
        """Parse a single finding section."""
        lines = section.split('\n')
        if not lines:
            return None

        # Extract title (first line)
        title_line = lines[0].strip()

        # Skip non-vulnerability sections (summary, statistics, etc.)
        skip_keywords = [
            'summary', 'statistics', 'table of contents', 'testing recommendations',
            'references', 'roadmap', 'priority remediation', 'next steps',
            'executive summary', 'risk classification', 'overview'
        ]
        if any(keyword in title_line.lower() for keyword in skip_keywords):
            return None

        # Remove numbering and severity markers from title
        title = re.sub(r'^\d+\.\s*', '', title_line)
        title = re.sub(r'^[🔴🟠🟡🔵⚪]\s*', '', title)

        # Extract severity
        severity = self._extract_severity(section)
        if not severity:
            return None  # Skip if no severity found

        # Extract metadata
        cwe = self._extract_cwe(section)
        cvss = self._extract_cvss(section)
        locations = self._extract_locations(section)
        priority = self._extract_priority(section)

        # Extract content sections
        description = self._extract_section(section, ['Description', 'Issue', 'Problem'])
        impact = self._extract_section(section, ['Impact', 'Security Impact', 'Risk'])
        recommendation = self._extract_section(section, ['Recommendation', 'Remediation', 'Fix', 'Solution'])

        # Extract code snippets
        code_snippets = self._extract_code_blocks(section)

        # Extract testing steps
        testing_steps = self._extract_testing_steps(section)

        # Extract references
        references = self._extract_references(section)

        return {
            'title': title,
            'severity': severity,
            'cwe': cwe,
            'cvss': cvss,
            'document': document,
            'component': component,
            'locations': locations,
            'description': description,
            'impact': impact,
            'recommendation': recommendation,
            'priority': priority,
            'code_snippets': code_snippets,
            'testing_steps': testing_steps,
            'references': references
        }

    def _extract_severity(self, section: str) -> Optional[str]:
        """Extract severity level from section."""
        # Look for severity markers
        severity_pattern = r'\*\*Severity:\*\*\s*(CRITICAL|HIGH|MEDIUM|LOW)'
        match = re.search(severity_pattern, section, re.IGNORECASE)
        if match:
            return match.group(1).upper()

        # Look for emoji indicators in title
        if '🔴' in section[:200]:
            if 'CRITICAL' in section[:200].upper():
                return 'CRITICAL'
            return 'HIGH'
        if '🟠' in section[:200]:
            return 'HIGH'
        if '🟡' in section[:200]:
            return 'MEDIUM'
        if '🔵' in section[:200]:
            return 'LOW'

        return None

    def _extract_cwe(self, section: str) -> str:
        """Extract CWE reference."""
        match = re.search(r'CWE-(\d+)', section)
        return match.group(1) if match else ''

    def _extract_cvss(self, section: str) -> str:
        """Extract CVSS score."""
        match = re.search(r'CVSS.*?(\d+\.\d+)', section)
        return match.group(1) if match else ''

    def _extract_locations(self, section: str) -> List[str]:
        """Extract affected file locations."""
        locations = []

        # Look for **Location:** line
        location_match = re.search(r'\*\*Location:\*\*\s*`([^`]+)`', section)
        if location_match:
            locations.append(location_match.group(1))

        # Look for file paths in backticks
        file_patterns = [
            r'`([^`]+\.php:\d+)`',
            r'`([^`]+\.ts:\d+)`',
            r'`([^`]+\.tsx:\d+)`',
            r'`([^`]+\.js:\d+)`',
            r'`([^`]+\.env)`',
        ]

        for pattern in file_patterns:
            matches = re.findall(pattern, section)
            locations.extend(matches)

        # Remove duplicates while preserving order
        seen = set()
        unique_locations = []
        for loc in locations:
            if loc not in seen:
                seen.add(loc)
                unique_locations.append(loc)

        return unique_locations[:10]  # Limit to first 10

    def _extract_priority(self, section: str) -> str:
        """Extract priority/timeline."""
        priority_patterns = [
            r'\*\*Priority:\*\*\s*([^\n]+)',
            r'(EMERGENCY[^\n]*)',
            r'(CRITICAL[^\n]*days)',
            r'(HIGH[^\n]*days)',
        ]

        for pattern in priority_patterns:
            match = re.search(pattern, section)
            if match:
                return match.group(1).strip()

        return ''

    def _extract_section(self, section: str, headers: List[str]) -> str:
        """Extract content under specific headers."""
        for header in headers:
            # Try ##, ###, or #### headers
            for level in ['##', '###', '####']:
                pattern = f'{level}\\s+{header}[\\s\\S]*?(?={level}|$)'
                match = re.search(pattern, section, re.IGNORECASE)
                if match:
                    content = match.group(0)
                    # Remove header line
                    content = re.sub(f'^{level}\\s+{header}\\s*\\n', '', content, flags=re.IGNORECASE)
                    # Remove next header if captured
                    content = re.sub(f'{level}[^\n]*$', '', content)
                    return content.strip()[:2000]  # Limit length

        return ''

    def _extract_code_blocks(self, section: str) -> List[tuple]:
        """Extract code blocks with language."""
        code_blocks = []
        pattern = r'```(\w+)?\n([\s\S]*?)```'
        matches = re.findall(pattern, section)

        for lang, code in matches[:5]:  # Limit to 5 code blocks
            lang = lang or 'text'
            code = code.strip()
            if code and len(code) < 1500:  # Skip very long blocks
                code_blocks.append((lang, code))

        return code_blocks

    def _extract_testing_steps(self, section: str) -> List[str]:
        """Extract testing/verification steps."""
        steps = []

        # Look for checklist items
        checklist_pattern = r'-\s*\[\s*\]\s*([^\n]+)'
        matches = re.findall(checklist_pattern, section)
        steps.extend(matches[:10])

        # Look for numbered lists in Testing section
        testing_section = self._extract_section(section, ['Testing', 'Verification', 'Test'])
        if testing_section:
            numbered_pattern = r'\d+\.\s*([^\n]+)'
            matches = re.findall(numbered_pattern, testing_section)
            steps.extend(matches[:10])

        return steps[:10]  # Limit to 10 steps

    def _extract_references(self, section: str) -> List[str]:
        """Extract reference links."""
        refs = []

        # Extract URLs from section
        url_pattern = r'https?://[^\s\)>]+'
        urls = re.findall(url_pattern, section)
        refs.extend(urls[:5])  # Limit to 5

        return refs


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

    def create_card(self, list_id: str, finding: Dict, position: int) -> Dict:
        """Create a Trello card from a finding."""
        # Build card title with emoji
        severity_emoji = {
            'CRITICAL': '🔴',
            'HIGH': '🟠',
            'MEDIUM': '🟡',
            'LOW': '🔵'
        }
        emoji = severity_emoji.get(finding['severity'], '⚪')
        title = f"{emoji} {finding['severity']}: {finding['title']}"

        # Build comprehensive description
        description = self._build_card_description(finding)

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

    def _build_card_description(self, finding: Dict) -> str:
        """Build rich markdown description for card."""
        desc_parts = []

        # Header with metadata
        desc_parts.append(f"# {finding['title']}\n")
        desc_parts.append(f"**Severity:** {finding['severity']}")

        if finding.get('cwe'):
            desc_parts.append(f"**CWE:** CWE-{finding['cwe']}")
        if finding.get('cvss'):
            desc_parts.append(f"**CVSS Score:** {finding['cvss']}")
        if finding.get('priority'):
            desc_parts.append(f"**Priority:** {finding['priority']}")

        desc_parts.append(f"**Component:** {finding['component']}")
        desc_parts.append(f"**Audit Document:** `{finding['document']}`")
        desc_parts.append("\n---\n")

        # Affected Files
        if finding.get('locations'):
            desc_parts.append("## 📍 Affected Files\n")
            for loc in finding['locations']:
                desc_parts.append(f"- `{loc}`")
            desc_parts.append("\n---\n")

        # Description
        if finding.get('description'):
            desc_parts.append("## 📝 Description\n")
            desc_parts.append(finding['description'])
            desc_parts.append("\n---\n")

        # Security Impact
        if finding.get('impact'):
            desc_parts.append("## ⚠️ Security Impact\n")
            desc_parts.append(finding['impact'])
            desc_parts.append("\n---\n")

        # Vulnerable Code
        if finding.get('code_snippets'):
            desc_parts.append("## 💣 Vulnerable Code\n")
            for lang, code in finding['code_snippets']:
                desc_parts.append(f"```{lang}\n{code}\n```\n")
            desc_parts.append("---\n")

        # Remediation Steps
        if finding.get('recommendation'):
            desc_parts.append("## ✅ Remediation Steps\n")
            desc_parts.append(finding['recommendation'])
            desc_parts.append("\n---\n")

        # Testing & Verification
        if finding.get('testing_steps'):
            desc_parts.append("## 🧪 Testing & Verification\n")
            for step in finding['testing_steps']:
                desc_parts.append(f"- [ ] {step}")
            desc_parts.append("\n---\n")

        # References
        if finding.get('references'):
            desc_parts.append("## 🔗 References\n")
            for ref in finding['references']:
                desc_parts.append(f"- {ref}")

        return '\n'.join(desc_parts)

    def add_label_to_card(self, card_id: str, label_id: str):
        """Add a label to a card."""
        self._request('POST', f'/cards/{card_id}/idLabels', params={'value': label_id})


def main():
    """Main execution function."""
    # Load environment variables
    load_dotenv()

    # Load configuration
    config_path = Path(__file__).parent / 'config.json'
    with open(config_path, 'r') as f:
        config = json.load(f)

    # Check for dry run
    dry_run = '--dry-run' in sys.argv

    # Validate required environment variables
    board_id = os.getenv('TRELLO_BOARD_ID')
    api_key = os.getenv('TRELLO_API_KEY')
    token = os.getenv('TRELLO_TOKEN')

    if not all([board_id, api_key, token]):
        print("❌ Error: Missing required environment variables")
        print("   Please set: TRELLO_API_KEY, TRELLO_TOKEN, TRELLO_BOARD_ID")
        print("   Copy .env.example to .env and fill in your credentials")
        sys.exit(1)

    # Initialize clients
    audit_path = os.getenv('AUDIT_DOCS_PATH', '../../docs/audit')
    parser = AuditParser(audit_path)

    print("📚 Parsing audit documents...")
    findings = parser.parse_all()
    print(f"✅ Found {len(findings)} vulnerabilities\n")

    if not findings:
        print("⚠️  No findings parsed. Check AUDIT_DOCS_PATH")
        sys.exit(1)

    # Sort by severity
    severity_priority = {s: i for i, s in enumerate(config['severity_order'])}
    findings.sort(key=lambda f: severity_priority.get(f['severity'], 999))

    # Dry run - just show what would be created
    if dry_run:
        print("🔍 DRY RUN MODE - No cards will be created\n")
        severity_counts = {}
        for finding in findings:
            severity = finding['severity']
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}.get(severity, '⚪')
            print(f"{emoji} {severity}: {finding['title']}")
            print(f"   Document: {finding['document']}")
            print(f"   Locations: {', '.join(finding['locations'][:3]) if finding['locations'] else 'None'}")
            print()

        print("\n📊 Summary:")
        for severity in config['severity_order']:
            count = severity_counts.get(severity, 0)
            if count > 0:
                emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}.get(severity, '⚪')
                print(f"   {emoji} {severity}: {count} cards")

        sys.exit(0)

    # Real run - create cards
    trello = TrelloClient(api_key=api_key, token=token)

    print("🔍 Finding 'ToDo' list on board...")
    todo_list_id = trello.get_list_by_name(board_id, config['todo_list_name'])

    if not todo_list_id:
        print(f"❌ Error: Could not find list '{config['todo_list_name']}' on board")
        print(f"   Board URL: https://trello.com/b/{board_id}")
        sys.exit(1)

    print(f"✅ Found list: {config['todo_list_name']}\n")

    print("🏷️  Setting up labels...")
    label_map = trello.ensure_labels(board_id, config['labels'])
    print(f"✅ Configured {len(label_map)} labels\n")

    print(f"📝 Creating {len(findings)} cards...\n")

    created = 0
    position = 1
    emoji_map = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}

    for finding in findings:
        try:
            # Create card
            card = trello.create_card(todo_list_id, finding, position)

            # Add severity label
            if finding['severity'] in label_map:
                trello.add_label_to_card(card['id'], label_map[finding['severity']])

            # Add component label
            if finding['component'].upper() in label_map:
                trello.add_label_to_card(card['id'], label_map[finding['component'].upper()])

            emoji = emoji_map.get(finding['severity'], '⚪')
            print(f"✅ [{created + 1}/{len(findings)}] {emoji} {finding['severity']}: {finding['title']}")

            created += 1
            position += 1

        except Exception as e:
            print(f"❌ Failed to create card: {finding['title']}")
            print(f"   Error: {e}")

    # Print summary
    print(f"\n🎉 Successfully created {created} Trello cards!\n")
    print("📊 Breakdown:")
    severity_counts = {}
    for finding in findings:
        severity_counts[finding['severity']] = severity_counts.get(finding['severity'], 0) + 1

    for severity in config['severity_order']:
        count = severity_counts.get(severity, 0)
        if count > 0:
            emoji = emoji_map.get(severity, '⚪')
            print(f"   {emoji} {severity}: {count} cards")

    print(f"\n🔗 View board: https://trello.com/b/{board_id}")


if __name__ == '__main__':
    main()

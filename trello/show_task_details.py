#!/usr/bin/env python3
"""
Show Detailed Task Information
================================

Displays full details of imported Trello cards including descriptions,
affected files, remediation steps, and checklists.

Usage:
    python show_task_details.py              # Show all tasks with full details
    python show_task_details.py <N>          # Show details for task N only
    python show_task_details.py --summary    # Show summary only
"""

import sys
import json
from pathlib import Path
from typing import Dict, Optional


def load_mapping():
    """Load task mapping."""
    mapping_file = Path(__file__).parent / 'task_mapping.json'
    if not mapping_file.exists():
        raise FileNotFoundError(
            "No task mapping found. Run 'python import_from_trello.py' first."
        )
    return json.loads(mapping_file.read_text())


def extract_sections_from_description(desc: str) -> Dict[str, str]:
    """Extract key sections from Trello card description."""
    sections = {
        'audit_document': '',
        'component': '',
        'affected_files': '',
        'description': '',
        'security_impact': '',
        'vulnerable_code': '',
        'remediation': '',
        'testing': ''
    }

    if not desc:
        return sections

    # Extract audit document and component from header (appears early in description)
    import re
    doc_match = re.search(r'\*\*Audit Document:\*\*\s*`([^`]+)`', desc)
    if doc_match:
        sections['audit_document'] = doc_match.group(1)

    component_match = re.search(r'\*\*Component:\*\*\s*(\w+)', desc)
    if component_match:
        sections['component'] = component_match.group(1)

    # Split by common section headers
    lines = desc.split('\n')
    current_section = None
    section_content = []

    for line in lines:
        # Check for section headers
        if '📍 Affected Files' in line or 'Affected Files' in line:
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
            current_section = 'affected_files'
            section_content = []
        elif '📝 Description' in line or line.startswith('## Description'):
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
            current_section = 'description'
            section_content = []
        elif '⚠️ Security Impact' in line or '⚠️  Security Impact' in line or 'Impact' in line:
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
            current_section = 'security_impact'
            section_content = []
        elif '💣 Vulnerable Code' in line:
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
            current_section = 'vulnerable_code'
            section_content = []
        elif '✅ Remediation' in line or 'Remediation Steps' in line:
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
            current_section = 'remediation'
            section_content = []
        elif '🧪 Testing' in line or 'Testing & Verification' in line:
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
            current_section = 'testing'
            section_content = []
        elif line.strip() == '---':
            # Section separator
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
                current_section = None
                section_content = []
        elif current_section:
            # Add to current section
            if not line.startswith('##'):  # Skip headers
                section_content.append(line)

    # Save last section
    if current_section and section_content:
        sections[current_section] = '\n'.join(section_content).strip()

    return sections


def display_task_details(task_idx: str, card_info: Dict):
    """Display detailed information for a single task."""
    severity = card_info.get('severity', 'UNKNOWN')
    emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}.get(severity, '⚪')

    print("\n" + "=" * 80)
    print(f"TASK [{task_idx}] - {emoji} {card_info['card_name']}")
    print("=" * 80)

    # Basic info
    print(f"\n📊 Severity: {emoji} {severity}")
    if card_info.get('labels'):
        print(f"🏷️  Labels: {', '.join(card_info['labels'])}")
    print(f"🔗 URL: {card_info['card_url']}")

    # Parse description sections
    desc = card_info.get('card_desc', '')
    if desc:
        sections = extract_sections_from_description(desc)

        # Show audit documentation reference
        if sections['audit_document']:
            audit_path = f"../../docs/audit/{sections['audit_document']}"
            if sections['component'] and sections['component'].lower() == 'frontend':
                audit_path = f"../../docs/audit/frontend/{sections['audit_document']}"

            print("\n" + "─" * 80)
            print("📖 ORIGINAL AUDIT DOCUMENTATION:")
            print("─" * 80)
            print(f"Document: {sections['audit_document']}")
            print(f"Path: {audit_path}")
            print(f"Component: {sections['component']}")
            print("\nFor full implementation details, reference the original audit document.")

        # Affected Files
        if sections['affected_files']:
            print("\n" + "─" * 80)
            print("📍 AFFECTED FILES:")
            print("─" * 80)
            print(sections['affected_files'])

        # Description
        if sections['description']:
            print("\n" + "─" * 80)
            print("📝 DESCRIPTION:")
            print("─" * 80)
            # Limit to first 500 chars for readability
            desc_preview = sections['description'][:500]
            if len(sections['description']) > 500:
                desc_preview += "\n... (truncated, see full details in Trello)"
            print(desc_preview)

        # Security Impact
        if sections['security_impact']:
            print("\n" + "─" * 80)
            print("⚠️  SECURITY IMPACT:")
            print("─" * 80)
            impact_preview = sections['security_impact'][:400]
            if len(sections['security_impact']) > 400:
                impact_preview += "\n... (truncated, see full details in Trello)"
            print(impact_preview)

        # Remediation
        if sections['remediation']:
            print("\n" + "─" * 80)
            print("✅ REMEDIATION STEPS:")
            print("─" * 80)
            print(sections['remediation'][:600])

    # Checklists
    if card_info.get('checklists'):
        print("\n" + "─" * 80)
        print("☑️  CHECKLISTS:")
        print("─" * 80)
        for checklist in card_info['checklists']:
            print(f"\n  {checklist['name']}:")
            for item in checklist.get('checkItems', []):
                status = '✓' if item['state'] == 'complete' else ' '
                print(f"    [{status}] {item['name']}")

    print("\n" + "=" * 80)


def main():
    """Main execution."""
    try:
        mapping = load_mapping()
    except FileNotFoundError as e:
        print(f"❌ {e}")
        sys.exit(1)

    # Check for specific task
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        task_idx = sys.argv[1]
        if task_idx not in mapping:
            print(f"❌ Task {task_idx} not found in mapping")
            print(f"   Available tasks: 0-{len(mapping)-1}")
            sys.exit(1)

        display_task_details(task_idx, mapping[task_idx])
        return

    # Check for summary flag
    if '--summary' in sys.argv:
        severity_counts = {}
        for info in mapping.values():
            sev = info['severity']
            severity_counts[sev] = severity_counts.get(sev, 0) + 1

        print(f"\nFound {len(mapping)} tasks to create:\n")
        for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
            if severity in severity_counts:
                emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}[severity]
                print(f"  {emoji} {severity}: {severity_counts[severity]}")
        return

    # Show all tasks with details
    print("\n" + "=" * 80)
    print("ALL IMPORTED TASKS - DETAILED VIEW")
    print("=" * 80)
    print(f"\nTotal tasks: {len(mapping)}")
    print("\nUse: python show_task_details.py <N> to see details for a specific task")
    print("=" * 80)

    for task_idx in sorted(mapping.keys(), key=int):
        card_info = mapping[task_idx]
        severity = card_info.get('severity', 'UNKNOWN')
        emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}.get(severity, '⚪')

        print(f"\n[{task_idx}] {emoji} {card_info['card_name']}")

        # Show affected files if available
        desc = card_info.get('card_desc', '')
        if desc:
            sections = extract_sections_from_description(desc)
            if sections['affected_files']:
                files = [line.strip() for line in sections['affected_files'].split('\n')
                        if line.strip() and line.strip().startswith('-')]
                if files:
                    print(f"     Files: {', '.join(files[:3])}")
                    if len(files) > 3:
                        print(f"            ... and {len(files) - 3} more")

        if card_info.get('labels'):
            print(f"     Labels: {', '.join(card_info['labels'])}")

        print(f"     Details: python show_task_details.py {task_idx}")


if __name__ == '__main__':
    main()

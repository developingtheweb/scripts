#!/usr/bin/env python3
"""
Export Tasks to Markdown
=========================

Exports imported Trello cards to a markdown file that can be attached
to Claude Code chat for task creation.

Usage:
    python export_tasks.py                  # Export to IMPORTED_TASKS.md
    python export_tasks.py --detailed       # Include full details
    python export_tasks.py --output file.md # Custom output file
"""

import sys
import json
from pathlib import Path
from typing import Dict


def load_mapping():
    """Load task mapping."""
    mapping_file = Path(__file__).parent / 'task_mapping.json'
    if not mapping_file.exists():
        raise FileNotFoundError(
            "No task mapping found. Run 'python import_from_trello.py' first."
        )
    return json.loads(mapping_file.read_text())


def extract_sections_from_description(desc: str) -> Dict[str, str]:
    """Extract key sections from card description."""
    import re

    sections = {
        'audit_document': '',
        'component': '',
        'affected_files': [],
        'description': '',
        'remediation': ''
    }

    if not desc:
        return sections

    # Extract audit document
    doc_match = re.search(r'\*\*Audit Document:\*\*\s*`([^`]+)`', desc)
    if doc_match:
        sections['audit_document'] = doc_match.group(1)

    # Extract component
    component_match = re.search(r'\*\*Component:\*\*\s*(\w+)', desc)
    if component_match:
        sections['component'] = component_match.group(1)

    # Extract affected files
    files_section = re.search(r'## 📍 Affected Files\s*(.*?)(?=\n##|\n---|\Z)', desc, re.DOTALL)
    if files_section:
        files_text = files_section.group(1)
        files = re.findall(r'-\s*`([^`]+)`', files_text)
        sections['affected_files'] = files

    # Extract description
    desc_section = re.search(r'## 📝 Description\s*(.*?)(?=\n##|\n---|\Z)', desc, re.DOTALL)
    if desc_section:
        sections['description'] = desc_section.group(1).strip()[:300]  # First 300 chars

    # Extract remediation
    rem_section = re.search(r'## ✅ Remediation Steps?\s*(.*?)(?=\n##|\n---|\Z)', desc, re.DOTALL)
    if rem_section:
        sections['remediation'] = rem_section.group(1).strip()[:400]  # First 400 chars

    return sections


def export_simple(mapping: Dict, output_file: Path):
    """Export simple task list for quick task creation."""
    content = []

    content.append("# Imported Trello Tasks\n")
    content.append("**Source:** Trello Board - Cyber Security\n")
    content.append(f"**Total Tasks:** {len(mapping)}\n")
    content.append("**Import Date:** Generated from import_from_trello.py\n")
    content.append("\n---\n")

    # Summary by severity
    severity_counts = {}
    for info in mapping.values():
        sev = info['severity']
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    content.append("## Summary by Severity\n\n")
    for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
        if severity in severity_counts:
            emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}[severity]
            content.append(f"- {emoji} **{severity}:** {severity_counts[severity]} tasks\n")

    content.append("\n---\n")
    content.append("## Task List\n\n")
    content.append("**Instructions for Claude:**\n")
    content.append("Please create tasks for each of the following items. ")
    content.append("Each task should use the task number as reference (e.g., Task 0, Task 1).\n\n")

    # Task list
    for task_idx in sorted(mapping.keys(), key=int):
        card_info = mapping[task_idx]
        severity = card_info.get('severity', 'UNKNOWN')
        emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}.get(severity, '⚪')

        # Clean the card name
        name = card_info['card_name']
        name = name.replace('🔴', '').replace('🟠', '').replace('🟡', '').replace('🔵', '')
        name = name.replace('CRITICAL:', '').replace('HIGH:', '').replace('MEDIUM:', '').replace('LOW:', '')
        name = name.strip()

        content.append(f"### Task {task_idx}: {emoji} {name}\n\n")
        content.append(f"- **Severity:** {severity}\n")

        if card_info.get('labels'):
            content.append(f"- **Labels:** {', '.join(card_info['labels'])}\n")

        content.append(f"- **Trello URL:** {card_info['card_url']}\n")
        content.append("\n")

    content.append("---\n\n")
    content.append("## Usage Instructions\n\n")
    content.append("After Claude creates the tasks:\n\n")
    content.append("1. View details for any task: `python show_task_details.py <N>`\n")
    content.append("2. View audit documentation: `python show_audit_doc.py <N>`\n")
    content.append("3. Work on the task with Claude\n")
    content.append("4. Move to UAT when complete: `python move_to_uat.py <N>`\n")

    # Write file
    output_file.write_text(''.join(content), encoding='utf-8')


def export_detailed(mapping: Dict, output_file: Path):
    """Export detailed task information including affected files and remediation."""
    content = []

    content.append("# Imported Trello Tasks - Detailed View\n")
    content.append("**Source:** Trello Board - Cyber Security\n")
    content.append(f"**Total Tasks:** {len(mapping)}\n")
    content.append("**Import Date:** Generated from import_from_trello.py\n")
    content.append("\n---\n")

    content.append("## Instructions for Claude\n\n")
    content.append("Please create tasks for each vulnerability listed below. ")
    content.append("Reference the affected files and remediation steps when working on each task.\n\n")
    content.append("---\n\n")

    # Detailed task list
    for task_idx in sorted(mapping.keys(), key=int):
        card_info = mapping[task_idx]
        severity = card_info.get('severity', 'UNKNOWN')
        emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}.get(severity, '⚪')

        # Clean the card name
        name = card_info['card_name']
        name = name.replace('🔴', '').replace('🟠', '').replace('🟡', '').replace('🔵', '')
        name = name.replace('CRITICAL:', '').replace('HIGH:', '').replace('MEDIUM:', '').replace('LOW:', '')
        name = name.strip()

        content.append(f"## Task {task_idx}: {emoji} {name}\n\n")
        content.append(f"**Severity:** {severity}\n\n")

        if card_info.get('labels'):
            content.append(f"**Labels:** {', '.join(card_info['labels'])}\n\n")

        # Extract detailed sections
        desc = card_info.get('card_desc', '')
        if desc:
            sections = extract_sections_from_description(desc)

            # Audit document reference
            if sections['audit_document']:
                audit_path = f"docs/audit/{sections['audit_document']}"
                if sections['component'] and sections['component'].lower() == 'frontend':
                    audit_path = f"docs/audit/frontend/{sections['audit_document']}"
                content.append(f"**Audit Document:** `{audit_path}`\n\n")

            # Affected files
            if sections['affected_files']:
                content.append("**Affected Files:**\n\n")
                for file in sections['affected_files'][:5]:  # Limit to first 5
                    content.append(f"- `{file}`\n")
                if len(sections['affected_files']) > 5:
                    content.append(f"- ... and {len(sections['affected_files']) - 5} more\n")
                content.append("\n")

            # Description preview
            if sections['description']:
                content.append("**Description:**\n\n")
                content.append(f"{sections['description']}\n\n")
                if len(sections['description']) >= 300:
                    content.append("*(Full description available in Trello card)*\n\n")

            # Remediation preview
            if sections['remediation']:
                content.append("**Remediation:**\n\n")
                content.append(f"{sections['remediation']}\n\n")
                if len(sections['remediation']) >= 400:
                    content.append("*(Full remediation steps available in Trello card)*\n\n")

        content.append(f"**Trello Card:** {card_info['card_url']}\n\n")
        content.append("**Commands:**\n")
        content.append(f"- View details: `python show_task_details.py {task_idx}`\n")
        content.append(f"- View audit doc: `python show_audit_doc.py {task_idx}`\n")
        content.append(f"- Move to UAT: `python move_to_uat.py {task_idx}`\n")
        content.append("\n---\n\n")

    # Write file
    output_file.write_text(''.join(content), encoding='utf-8')


def main():
    """Main execution."""
    try:
        mapping = load_mapping()
    except FileNotFoundError as e:
        print(f"❌ {e}")
        sys.exit(1)

    # Parse arguments
    detailed = '--detailed' in sys.argv or '-d' in sys.argv

    # Get output file
    output_file = None
    if '--output' in sys.argv:
        idx = sys.argv.index('--output')
        if idx + 1 < len(sys.argv):
            output_file = Path(sys.argv[idx + 1])

    if not output_file:
        output_file = Path(__file__).parent / 'IMPORTED_TASKS.md'

    # Export
    if detailed:
        export_detailed(mapping, output_file)
        print(f"✅ Exported {len(mapping)} tasks with detailed information to:")
    else:
        export_simple(mapping, output_file)
        print(f"✅ Exported {len(mapping)} tasks to:")

    print(f"   {output_file.absolute()}")
    print(f"\n📎 You can now attach this file to the Claude Code chat and ask:")
    print(f'   "Read IMPORTED_TASKS.md and create tasks for all items listed"')

    # Show summary
    severity_counts = {}
    for info in mapping.values():
        sev = info['severity']
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    print(f"\n📊 Summary:")
    for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
        if severity in severity_counts:
            emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '🔵'}[severity]
            print(f"   {emoji} {severity}: {severity_counts[severity]}")


if __name__ == '__main__':
    main()

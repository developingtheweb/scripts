#!/usr/bin/env python3
"""
Show Audit Documentation for Task
===================================

Opens and displays the original audit documentation that corresponds
to a Trello task, providing full implementation context.

Usage:
    python show_audit_doc.py <task_index>     # Show audit doc for task N
    python show_audit_doc.py <task_index> -f  # Show full audit document
"""

import sys
import json
import re
from pathlib import Path
from typing import Optional, Dict


def load_mapping():
    """Load task mapping."""
    mapping_file = Path(__file__).parent / 'task_mapping.json'
    if not mapping_file.exists():
        raise FileNotFoundError(
            "No task mapping found. Run 'python import_from_trello.py' first."
        )
    return json.loads(mapping_file.read_text())


def extract_audit_info(card_desc: str) -> Dict[str, str]:
    """Extract audit document reference from card description."""
    info = {
        'document': '',
        'component': '',
        'title': ''
    }

    if not card_desc:
        return info

    # Extract audit document
    doc_match = re.search(r'\*\*Audit Document:\*\*\s*`([^`]+)`', card_desc)
    if doc_match:
        info['document'] = doc_match.group(1)

    # Extract component
    component_match = re.search(r'\*\*Component:\*\*\s*(\w+)', card_desc)
    if component_match:
        info['component'] = component_match.group(1)

    return info


def get_audit_doc_path(document: str, component: str) -> Path:
    """Get path to audit document."""
    base_path = Path(__file__).parent.parent.parent / 'docs' / 'audit'

    if component.lower() == 'frontend':
        return base_path / 'frontend' / document
    else:
        return base_path / document


def find_vulnerability_section(content: str, title: str) -> Optional[str]:
    """Find the specific vulnerability section in the audit document."""
    # Try to find the section that matches the title
    # Look for ### headers that contain similar text
    lines = content.split('\n')
    section_lines = []
    in_section = False
    header_found = False

    # Clean the title for comparison
    clean_title = title.lower()
    clean_title = re.sub(r'^[🔴🟠🟡🔵⚪]\s*', '', clean_title)  # Remove emoji
    clean_title = re.sub(r'^(critical|high|medium|low):\s*', '', clean_title, flags=re.IGNORECASE)
    clean_title = clean_title.strip()

    for i, line in enumerate(lines):
        # Check if this is a header that matches our vulnerability
        if line.startswith('###'):
            # If we were in a section, we've reached the next one
            if in_section:
                break

            # Check if this header matches our title
            clean_header = line.lower()
            clean_header = re.sub(r'^###\s*\d+\.\s*', '', clean_header)  # Remove ### and numbering
            clean_header = re.sub(r'^[🔴🟠🟡🔵⚪]\s*', '', clean_header)  # Remove emoji
            clean_header = re.sub(r'^(critical|high|medium|low):\s*', '', clean_header, flags=re.IGNORECASE)
            clean_header = clean_header.strip()

            # Fuzzy match - if most words match
            if clean_title in clean_header or clean_header in clean_title:
                in_section = True
                header_found = True
                section_lines.append(line)
            elif header_found:
                # We've moved past our section
                break
        elif in_section:
            section_lines.append(line)

    if section_lines:
        return '\n'.join(section_lines)

    return None


def display_audit_section(task_idx: str, card_info: Dict, show_full: bool = False):
    """Display the relevant audit documentation section."""
    # Extract audit info
    desc = card_info.get('card_desc', '')
    audit_info = extract_audit_info(desc)

    if not audit_info['document']:
        print(f"❌ No audit document reference found for task {task_idx}")
        print("   This card may not have been created from audit documentation")
        return

    # Get document path
    doc_path = get_audit_doc_path(audit_info['document'], audit_info['component'])

    if not doc_path.exists():
        print(f"❌ Audit document not found: {doc_path}")
        print(f"   Expected path: {doc_path}")
        return

    # Read document
    content = doc_path.read_text(encoding='utf-8')

    print("\n" + "=" * 80)
    print(f"AUDIT DOCUMENTATION FOR TASK [{task_idx}]")
    print("=" * 80)
    print(f"\nDocument: {audit_info['document']}")
    print(f"Path: {doc_path}")
    print(f"Component: {audit_info['component']}")
    print("=" * 80)

    if show_full:
        # Show entire document
        print("\n" + content)
    else:
        # Try to find the specific vulnerability section
        section = find_vulnerability_section(content, card_info['card_name'])

        if section:
            print("\n📄 RELEVANT SECTION:")
            print("─" * 80)
            print(section)
            print("\n" + "─" * 80)
            print(f"\n💡 Tip: Use 'python show_audit_doc.py {task_idx} -f' to see the full document")
        else:
            print("\n⚠️  Could not automatically find the specific section.")
            print(f"   Opening full document at: {doc_path}")
            print("\n📄 FULL DOCUMENT:")
            print("─" * 80)
            print(content[:2000])
            print("\n... (truncated)")
            print("\n" + "─" * 80)
            print(f"\n💡 Use 'python show_audit_doc.py {task_idx} -f' to see the entire document")


def main():
    """Main execution."""
    if len(sys.argv) < 2:
        print("""
Usage:
  python show_audit_doc.py <task_index>     # Show relevant section for task
  python show_audit_doc.py <task_index> -f  # Show full audit document

Examples:
  python show_audit_doc.py 0      # Show audit section for task 0
  python show_audit_doc.py 0 -f   # Show full audit document for task 0
        """)
        sys.exit(1)

    try:
        mapping = load_mapping()
    except FileNotFoundError as e:
        print(f"❌ {e}")
        sys.exit(1)

    task_idx = sys.argv[1]
    show_full = '-f' in sys.argv or '--full' in sys.argv

    if task_idx not in mapping:
        print(f"❌ Task {task_idx} not found in mapping")
        print(f"   Available tasks: 0-{len(mapping)-1}")
        sys.exit(1)

    display_audit_section(task_idx, mapping[task_idx], show_full)


if __name__ == '__main__':
    main()

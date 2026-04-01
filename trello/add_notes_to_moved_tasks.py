#!/usr/bin/env python3
"""
Add deployment notes to already-moved UAT tasks.

This script helps batch-add deployment notes to tasks that were already moved to UAT.
"""

import json
import sys
from pathlib import Path

def get_moved_tasks():
    """Get list of tasks already moved to UAT."""
    mapping_file = Path(__file__).parent / 'task_mapping.json'

    with open(mapping_file, 'r') as f:
        mapping = json.load(f)

    moved_tasks = []
    for task_id, info in mapping.items():
        if info.get('moved_to_uat'):
            moved_tasks.append({
                'id': task_id,
                'name': info.get('card_name', 'Unknown'),
                'severity': info.get('severity', 'UNKNOWN')
            })

    return sorted(moved_tasks, key=lambda x: int(x['id']))

def generate_generic_notes(task_name):
    """Generate generic deployment notes template for a task."""
    return f"""## Deployment Notes for: {task_name}

### Deployment Steps

1. **Code Changes:**
   - Security fix implemented
   - Review code changes in pull request

2. **Configuration:**
   - No configuration changes required (code-only fix)
   - Verify existing configurations are correct

3. **Testing:**
   ```bash
   # Run relevant tests
   php artisan test --filter=<TestName>
   ```

4. **Deploy:**
   ```bash
   # Standard deployment process
   git pull origin main
   composer install --no-dev
   php artisan config:cache
   php artisan route:cache
   ```

### Testing Checklist

- [ ] All tests pass
- [ ] Security vulnerability is fixed
- [ ] No regressions in existing functionality
- [ ] Error handling works correctly
- [ ] Logs are clean (no sensitive data)
- [ ] Performance is acceptable

### Environment-Specific Notes

**Production:**
- Monitor logs after deployment
- Watch for any unusual errors

**Staging:**
- Test with production-like data
- Verify fix works as expected

**Local Development:**
- Run full test suite
- Manual testing of affected functionality

### Rollback Plan

If issues occur:
1. Git revert the commit: `git revert <commit-hash>`
2. Redeploy: `git pull && composer install --no-dev`
3. Clear caches: `php artisan config:clear && php artisan cache:clear`
4. Monitor logs for stability

### Security Considerations

- This is a security fix - rollback only if critical regression
- Monitor for attempted exploits in logs
- Verify security measures are working
"""

def main():
    moved_tasks = get_moved_tasks()

    if not moved_tasks:
        print("No tasks have been moved to UAT yet.")
        return

    print("\n" + "=" * 80)
    print("TASKS ALREADY MOVED TO UAT")
    print("=" * 80)
    print(f"\nFound {len(moved_tasks)} tasks:\n")

    for task in moved_tasks:
        severity_emoji = {
            'CRITICAL': '🔴',
            'HIGH': '🟠',
            'MEDIUM': '🟡',
            'LOW': '🔵'
        }.get(task['severity'], '⚪')

        print(f"  [{task['id']}] {severity_emoji} {task['name']}")

    print("\n" + "=" * 80)
    print("\nTo add deployment notes to these tasks:\n")

    print("OPTION 1: Use generic template for each task")
    print("-" * 80)
    for task in moved_tasks:
        print(f"\n# Task {task['id']}: Generate and save notes")
        print(f"python3 add_notes_to_moved_tasks.py --generate {task['id']} > task_{task['id']}_notes.md")
        print(f"# Edit task_{task['id']}_notes.md as needed, then:")
        print(f"python3 move_to_uat.py {task['id']} --notes-file task_{task['id']}_notes.md")

    print("\n\nOPTION 2: Generate all notes at once")
    print("-" * 80)
    print("python3 add_notes_to_moved_tasks.py --generate-all")
    print("# This creates task_N_notes.md for each moved task")
    print("# Edit each file as needed, then add to Trello:")
    for task in moved_tasks:
        print(f"python3 move_to_uat.py {task['id']} --notes-file task_{task['id']}_notes.md")

    print("\n\nOPTION 3: Add quick inline notes")
    print("-" * 80)
    for task in moved_tasks:
        print(f'python3 move_to_uat.py {task["id"]} --notes "Security fix deployed. Run tests and monitor logs."')

    print("\n" + "=" * 80)

    # Handle --generate flag
    if len(sys.argv) > 2 and sys.argv[1] == '--generate':
        task_id = sys.argv[2]
        task = next((t for t in moved_tasks if t['id'] == task_id), None)
        if task:
            print(generate_generic_notes(task['name']))
        else:
            print(f"Error: Task {task_id} not found or not moved to UAT", file=sys.stderr)
            sys.exit(1)

    # Handle --generate-all flag
    elif len(sys.argv) > 1 and sys.argv[1] == '--generate-all':
        for task in moved_tasks:
            filename = f"task_{task['id']}_notes.md"
            with open(filename, 'w') as f:
                f.write(generate_generic_notes(task['name']))
            print(f"✅ Generated {filename}")

        print("\n✨ All notes generated! Edit each file as needed, then add to Trello.")

if __name__ == '__main__':
    main()

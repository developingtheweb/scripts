# Quick Start Guide - Trello Import Workflow

## Import Trello Cards to Chat Tasks

### Quick Commands

```bash
# 0. Activate virtual environment first!
source venv/bin/activate

# 1. Import cards from "To Do" list
python import_from_trello.py

# 2. View task list
python create_tasks.py

# 3. View detailed info for a specific task
python show_task_details.py 0

# 4. View original audit documentation for a task
python show_audit_doc.py 0        # Show relevant section
python show_audit_doc.py 0 -f     # Show full document

# 5. View all tasks with details
python show_task_details.py

# 6. Generate deployment notes (optional)
python generate_deployment_notes.py --example CORS

# 7. Move task N to UAT when completed
python move_to_uat.py 0                                    # Basic move
python move_to_uat.py 0 --notes "Update .env files"        # With inline notes
python move_to_uat.py 0 --notes-file deployment_notes.md   # With notes file

# 8. Check task mapping
python move_to_uat.py --show-mapping
```

### Workflow in 5 Steps

#### 1️⃣ Import from Trello

```bash
cd scripts/trello-import
source venv/bin/activate   # Activate virtual environment first!
python import_from_trello.py
```

This automatically:
- Pulls all cards from the "To Do" list
- Creates `task_mapping.json` (task index → Trello card mapping)
- Generates `IMPORTED_TASKS.md` (ready to attach to Claude chat)

#### 2️⃣ View Task Details

See what needs to be done:
```bash
python show_task_details.py 0    # View details for task 0
python show_task_details.py      # List all tasks with affected files
```

This shows:
- Affected files
- Description
- Security impact
- Remediation steps
- Checklists

#### 3️⃣ Create Tasks in Chat

**Option A: Attach the file (RECOMMENDED)**

In Claude Code chat, attach `IMPORTED_TASKS.md` and say:
```
Read IMPORTED_TASKS.md and create tasks for all items listed
```

**Option B: Paste task list**

Or simply tell Claude:
```
Create tasks 0-15 from the Trello import
```

Claude will create tasks numbered 0, 1, 2, etc. that match the imported cards.

#### 4️⃣ Work on Tasks

For each task, view its details and audit documentation:
```bash
# View task summary with affected files and remediation
python show_task_details.py 0

# View the original audit documentation for full context
python show_audit_doc.py 0
```

This shows you:
- What files to fix
- What the issue is
- How to fix it
- Original audit documentation with full implementation details

#### 5️⃣ Move Completed Tasks to UAT

After completing task 0, add deployment notes and move to UAT:

**Option A: Generate deployment notes first**
```bash
# Generate notes from template/example
python generate_deployment_notes.py --example CORS > deployment_notes.md

# Edit deployment_notes.md as needed

# Move to UAT with notes
python move_to_uat.py 0 --notes-file deployment_notes.md
```

**Option B: Quick move with inline notes**
```bash
python move_to_uat.py 0 --notes "Update CORS_ALLOWED_ORIGINS in .env and run php artisan config:cache"
```

**Option C: Move without notes**
```bash
python move_to_uat.py 0
```

Or ask Claude to generate notes and move:
```
Generate deployment notes for task 0 and move it to UAT
```

---

## Board Structure

Your board needs these lists:
- **To Do** - Import source
- **UAT** - Completed tasks destination

---

## Files Generated

- `task_mapping.json` - Links task indices to Trello card IDs
  - Maps task 0 → card ID abc123
  - Maps task 1 → card ID def456
  - etc.

---

## Common Tasks

**See what tasks are available:**
```bash
python create_tasks.py              # Quick list
python show_task_details.py         # All tasks with file info
```

**View full details for a specific task:**
```bash
python show_task_details.py 0       # Shows affected files, description, remediation steps
python show_audit_doc.py 0          # Shows original audit documentation
python show_audit_doc.py 0 -f       # Shows full audit document
```

**Check if tasks moved to UAT:**
```bash
python move_to_uat.py --show-mapping
```

**Re-import latest cards:**
```bash
python import_from_trello.py
```

**View board lists:**
```bash
python move_to_uat.py --list-boards
```

---

## Example Session

```bash
# Activate environment
$ cd scripts/trello-import
$ source venv/bin/activate

# Import
(venv) $ python import_from_trello.py
✅ Found 12 cards
💾 Saved mapping to task_mapping.json
📝 Exported tasks to IMPORTED_TASKS.md

# View the exported file (optional)
(venv) $ cat IMPORTED_TASKS.md
# Imported Trello Tasks
...

# Or view task list in terminal
(venv) $ python create_tasks.py
[0] 🔴 SQL Injection in User Authentication
[1] 🟠 Missing CSRF Protection
...

# View details for task 0
(venv) $ python show_task_details.py 0
================================================================================
TASK [0] - 🔴 CRITICAL: SQL Injection in User Authentication
================================================================================

📊 Severity: 🔴 CRITICAL
🏷️  Labels: 🔴 Critical, Backend
🔗 URL: https://trello.com/c/abc123/...

────────────────────────────────────────────────────────────────────────────────
📍 AFFECTED FILES:
────────────────────────────────────────────────────────────────────────────────
- `app/Http/Controllers/AuthController.php:42`
- `app/Models/User.php:156`

────────────────────────────────────────────────────────────────────────────────
📝 DESCRIPTION:
────────────────────────────────────────────────────────────────────────────────
The login endpoint directly concatenates user input into SQL queries...

────────────────────────────────────────────────────────────────────────────────
✅ REMEDIATION STEPS:
────────────────────────────────────────────────────────────────────────────────
1. Replace raw SQL with parameterized queries
2. Use Laravel's query builder or Eloquent ORM
3. Implement input validation and sanitization
...

# In Claude Code chat (attach IMPORTED_TASKS.md file):
User: Read IMPORTED_TASKS.md and create tasks for all items
Claude: [Creates tasks 0-11 from the file]

# Work on tasks...
User: Show me details for task 0
Claude: [Runs python show_task_details.py 0]

User: Show me the audit documentation for task 0
Claude: [Runs python show_audit_doc.py 0]

User: Let's fix task 0 - the SQL injection in AuthController.php:42
Claude: [reads audit doc, opens the file, and works on the issue with full context]

# Move to UAT
(venv) $ python move_to_uat.py 0
✅ Successfully moved to UAT!
```

---

## Troubleshooting

**No cards found:**
- Check that "To Do" list exists on board
- Verify board ID in `.env` is correct

**Task not in mapping:**
- Run `python import_from_trello.py` first
- Check `task_mapping.json` exists

**Can't find UAT list:**
- Verify "UAT" list exists on board
- Run `python move_to_uat.py --list-boards` to see available lists

---

## Configuration

All credentials are in `.env`:
```env
TRELLO_API_KEY=your_key
TRELLO_TOKEN=your_token
TRELLO_BOARD_ID=bL6QOwEc
```

Board: https://trello.com/b/bL6QOwEc/cyber-security

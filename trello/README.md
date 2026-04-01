# Trello Import Scripts

Automated scripts to import documentation into Trello boards as actionable task cards.

## Overview

Two Python scripts that parse markdown documentation and create organized Trello cards:

1. **`parse_audits.py`** - Security audit vulnerabilities → Trello cards
2. **`parse_testing_tasks.py`** - Testing strategy tasks → Trello cards

Both scripts create comprehensive cards with:
- Structured data extraction from markdown
- Rich card descriptions with checklists
- Automatic label assignment
- Priority-based ordering
- Dry-run mode for preview

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Script 1: Security Audits](#script-1-parse_auditspy)
5. [Script 2: Testing Tasks](#script-2-parse_testing_taskspy)
6. [Script 3: Import from Trello](#script-3-import-from-trello)
7. [Troubleshooting](#troubleshooting)
8. [Customization](#customization)

---

## Prerequisites

- Python 3.7 or higher
- Trello account with API access
- Existing Trello board(s) with "To Do" list

## Installation

1. Navigate to the script directory:
```bash
cd /home/dtw/Dev/projects/avio/scripts/trello-import
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
```

4. Edit `.env` with your Trello credentials (see Configuration section below)

## Configuration

### Getting Trello Credentials

1. **API Key**: Visit [https://trello.com/app-key](https://trello.com/app-key)
   - Copy your API key from the page

2. **API Token**: On the same page, click the "Token" link
   - Authorize the application
   - Copy the generated token

3. **Board ID**: From your Trello board URL
   - Example: `https://trello.com/b/bL6QOwEc/cyber-security`
   - The board ID is: `bL6QOwEc`

### Environment Variables

Edit the `.env` file with your credentials:

```env
TRELLO_API_KEY=your_api_key_here
TRELLO_TOKEN=your_token_here

# Board IDs
TRELLO_BOARD_ID=your_security_board_id       # For security audits
TRELLO_TESTING_BOARD_ID=lc5AuSj1              # For testing tasks

AUDIT_DOCS_PATH=../../docs/audit
```

### Board Configuration

Edit `config.json` to customize:

- **todo_list_name**: Name of the list where cards will be created (default: "ToDo")
- **severity_order**: Card ordering by severity (default: CRITICAL, HIGH, MEDIUM, LOW)
- **labels**: Label colors and names for severity levels and components

---

## Script 1: `parse_audits.py`

### Purpose
Imports security vulnerabilities from audit documentation into Trello cards.

### Source Documents
- Backend: `../../docs/audit/*.md` (6 documents)
- Frontend: `../../docs/audit/frontend/*.md` (7 documents)

### Target Board
Uses `TRELLO_BOARD_ID` environment variable.

### Usage

#### Dry Run (Recommended First)
Preview what will be created without making any API calls:

```bash
python parse_audits.py --dry-run
```

Output:
```
📚 Parsing audit documents...
✅ Found 45 vulnerabilities

🔍 DRY RUN MODE - No cards will be created

🔴 CRITICAL: SQL Injection in User Authentication
   Document: 01-authentication-authorization.md
   Locations: app/Http/Controllers/AuthController.php:42

📊 Summary:
   🔴 CRITICAL: 8 cards
   🟠 HIGH: 15 cards
   🟡 MEDIUM: 18 cards
   🔵 LOW: 4 cards
```

#### Full Import
Create all Trello cards:

```bash
python parse_audits.py
```

Expected output:
```
📚 Parsing audit documents...
✅ Found 45 vulnerabilities

🔍 Finding 'To Do' list on board...
✅ Found list: To Do

🏷️  Setting up labels...
✅ Configured 6 labels

📝 Creating 45 cards...

✅ [1/45] 🔴 CRITICAL: SQL Injection in User Authentication
✅ [2/45] 🔴 CRITICAL: Hardcoded Credentials
...
✅ [45/45] 🔵 LOW: Missing Security Headers

🎉 Successfully created 45 Trello cards!

📊 Breakdown:
   🔴 CRITICAL: 8 cards
   🟠 HIGH: 15 cards
   🟡 MEDIUM: 18 cards
   🔵 LOW: 4 cards

🔗 View board: https://trello.com/b/bL6QOwEc
```

### Card Structure

**Title:**
```
🔴 CRITICAL: SQL Injection in User Authentication
```

**Description:**
```markdown
# SQL Injection in User Authentication

**Severity:** CRITICAL
**CWE:** CWE-89
**CVSS Score:** 9.8
**Priority:** EMERGENCY - Fix within 24 hours
**Component:** Backend
**Audit Document:** `01-authentication-authorization.md`

---

## 📍 Affected Files
- `app/Http/Controllers/AuthController.php:42`
- `app/Models/User.php:156`

---

## 📝 Description
[Detailed vulnerability description]

---

## ⚠️ Security Impact
[Impact analysis]

---

## 💣 Vulnerable Code
```php
[Code snippet]
```

---

## ✅ Remediation Steps
[Step-by-step fix instructions]

---

## 🧪 Testing & Verification
- [ ] Test with malicious input
- [ ] Verify parameterized queries

---

## 🔗 References
- https://owasp.org/...
```

**Labels:**
- Severity: 🔴 Critical / 🟠 High / 🟡 Medium / 🔵 Low
- Component: Backend / Frontend

---

## Script 2: `parse_testing_tasks.py`

### Purpose
Imports testing implementation tasks from the testing strategy document into Trello cards.

### Source Document
- `../../docs/TESTING-STRATEGY.md`

### Target Board
Uses `TRELLO_TESTING_BOARD_ID` environment variable (defaults to `lc5AuSj1`).

### Usage

#### Dry Run (Recommended First)
Preview what will be created:

```bash
python parse_testing_tasks.py --dry-run
```

Output:
```
📚 Parsing testing strategy document...
✅ Found 17 tasks

🔍 DRY RUN MODE - No cards will be created

🔴 📅 P0 PHASE: Phase 1: Foundation
   Timeline: Week 1-2
   Tasks: 5

🔴 ✨ P0 FEATURE: Authentication & Authorization
   Components: 7
   Tests: 6 unit, 7 integration, 4 e2e

📊 Summary by Priority:
   🔴 P0: 5 tasks
   🟠 P1: 8 tasks
   🟡 P2: 4 tasks

📊 Summary by Type:
   📅 PHASE: 6 tasks
   ✨ FEATURE: 11 tasks
```

#### Full Import
Create all Trello cards:

```bash
python parse_testing_tasks.py
```

Expected output:
```
📚 Parsing testing strategy document...
✅ Found 17 tasks

🔍 Finding 'To Do' list on board...
✅ Found list: To Do

🏷️  Setting up labels...
✅ Configured 7 labels

📝 Creating 17 cards...

✅ [1/17] 🔴 📅 P0: Phase 1: Foundation
✅ [2/17] 🔴 ✨ P0: Authentication & Authorization
...
✅ [17/17] 🟡 ✨ P2: Chat & Messaging

🎉 Successfully created 17 Trello cards!

📊 Breakdown by Priority:
   🔴 P0: 5 tasks
   🟠 P1: 8 tasks
   🟡 P2: 4 tasks

📊 Breakdown by Type:
   📅 PHASE: 6 tasks
   ✨ FEATURE: 11 tasks

🔗 View board: https://trello.com/b/lc5AuSj1
```

### Card Structure

#### Phase Cards
**Title:**
```
🔴 P0: Phase 1: Foundation
```

**Description:**
```markdown
# Phase 1: Foundation

**Priority:** P0
**Type:** PHASE
**Timeline:** Week 1-2
**Phase:** 1

---

## 🎯 Goal
Set up testing infrastructure and test core authentication

---

## ✅ Tasks
- [ ] Install Testing Dependencies
- [ ] Configure Test Runners
- [ ] Create Test Utils
- [ ] Set Up MSW
- [ ] Implement Authentication Tests (P0)

---

## 🎁 Deliverables
- ✅ All testing tools configured
- ✅ Mock data structure established
- ✅ Authentication fully tested
- ✅ ~15-20 tests passing

---

## 📖 Documentation
See [Testing Strategy Document](../../docs/TESTING-STRATEGY.md)
```

#### Feature Cards
**Title:**
```
🔴 P0: Authentication & Authorization
```

**Description:**
```markdown
# Authentication & Authorization

**Priority:** P0
**Type:** FEATURE
**Feature #:** 1

---

## 📁 Components/Files
- `context/auth-context.tsx`
- `app/login/page.tsx`
- `app/register/page.tsx`

---

## 🧪 Unit Tests
- [ ] login() stores token and fetches profile
- [ ] logout() clears token and redirects
- [ ] hasRole() correctly checks user roles

---

## 🔗 Integration Tests
- [ ] validates email format
- [ ] toggles password visibility
- [ ] successful login redirects to /flights

---

## 🌐 E2E Tests
- [ ] complete registration flow
- [ ] login and access protected route
- [ ] idle timeout modal works

---

## 📂 Implementation Files
- `__tests__/unit/context/auth-context.test.tsx`
- `__tests__/integration/app/login.test.tsx`
- `__tests__/e2e/auth.spec.ts`

---

## 📖 Documentation
See [Testing Strategy Document](../../docs/TESTING-STRATEGY.md)
```

**Labels:**
- Priority: 🔴 P0 / 🟠 P1 / 🟡 P2 / 🔵 P3
- Type: 📅 Phase / ✨ Feature
- Category: 🧪 Testing

---

## Script 3: Import from Trello

### Purpose
**Reverse workflow**: Import cards from Trello "To Do" list into Claude Code chat as tasks, then move completed tasks to "UAT" list.

### Scripts

Three scripts work together to manage the Trello → Chat workflow:

1. **`import_from_trello.py`** - Import cards from To Do list
2. **`create_tasks.py`** - Display tasks to create in chat
3. **`move_to_uat.py`** - Move completed tasks to UAT

### Workflow

#### Step 1: Import Cards from Trello

Import all cards from the "To Do" list:

```bash
python import_from_trello.py
```

Output:
```
📥 Importing cards from Trello 'To Do' list...
✅ Found 12 cards

💾 Saved mapping to task_mapping.json

======================================================================
IMPORTED CARDS
======================================================================

[0] 🔴 CRITICAL: SQL Injection in User Authentication
    Labels: 🔴 Critical, Backend
    Description: SQL injection vulnerability found in login endpoint...
    Checklists: 1 (2/5 items completed)
    URL: https://trello.com/c/abc123/...

[1] 🟠 HIGH: Missing CSRF Protection
    Labels: 🟠 High, Backend
    URL: https://trello.com/c/def456/...

...

======================================================================
Total: 12 cards
======================================================================

📊 Breakdown by Severity:
   🔴 CRITICAL: 3
   🟠 HIGH: 5
   🟡 MEDIUM: 4

💡 Next steps:
   1. Ask Claude to create tasks from the imported cards
   2. Work on tasks in the chat
   3. Use move_to_uat.py to move completed tasks to UAT
```

This creates a mapping file (`task_mapping.json`) that links task indices (0, 1, 2...) to Trello card IDs.

#### Step 2: View Tasks to Create

Display the imported tasks in a format ready to share with Claude:

```bash
python create_tasks.py
```

Output:
```
======================================================================
TASKS TO CREATE IN CHAT
======================================================================

[0] 🔴 CRITICAL: SQL Injection in User Authentication
     Labels: 🔴 Critical, Backend

[1] 🟠 HIGH: Missing CSRF Protection
     Labels: 🟠 High, Backend

...

======================================================================
Total: 12 tasks
======================================================================

📋 Copy this information to tell Claude:
──────────────────────────────────────────────────────────────────────
Create 12 tasks from the Trello import:

0. SQL Injection in User Authentication
1. Missing CSRF Protection
2. Weak Password Policy
...
──────────────────────────────────────────────────────────────────────
```

#### Step 3: Create Tasks in Claude Code Chat

In the chat, tell Claude to create tasks:

```
User: Create 12 tasks from the Trello import:
0. SQL Injection in User Authentication
1. Missing CSRF Protection
2. Weak Password Policy
...

Claude: [Uses TodoWrite tool to create 12 tasks]
```

Claude will create tasks in the chat that correspond to each Trello card.

#### Step 4: Work on Tasks

Work through the tasks in the chat as normal. Claude will mark tasks as `in_progress` and `completed`.

#### Step 5: Move Completed Tasks to UAT

When a task is completed, move its corresponding Trello card to UAT:

**Basic move (no notes):**
```bash
python move_to_uat.py 0
```

**Move with deployment notes (inline):**
```bash
python move_to_uat.py 0 --notes "Update CORS_ALLOWED_ORIGINS in .env and run php artisan config:cache"
```

**Move with deployment notes (from file):**
```bash
python move_to_uat.py 0 --notes-file deployment_notes.md
```

Output:
```
🔍 Finding UAT list...
📤 Moving card to UAT: SQL Injection in User Authentication
📝 Adding deployment notes...
✅ Successfully moved to UAT!
✅ Deployment notes added!
   Card URL: https://trello.com/c/abc123/...
```

Or ask Claude to do it:
```
User: Move task 0 to UAT
Claude: [Runs python move_to_uat.py 0]
```

#### Step 5.5: Adding Deployment Notes

For consistent deployment documentation, use the provided template:

**View template:**
```bash
cat DEPLOYMENT_NOTES_TEMPLATE.md
```

**Create deployment notes for a task:**
```bash
# Edit deployment_notes.md with deployment steps, testing checklist, etc.
# Then move to UAT with notes
python move_to_uat.py 0 --notes-file deployment_notes.md
```

**Add notes to already-moved task:**
```bash
# You can add notes even if the card is already in UAT
python move_to_uat.py 0 --notes-file additional_notes.md
```

**Recommended deployment notes structure:**
- **Deployment Steps**: Configuration changes, database migrations, commands to run
- **Testing Checklist**: What to verify in each environment
- **Environment-Specific Notes**: Production vs staging vs local differences
- **Rollback Plan**: How to undo changes if issues occur

See [DEPLOYMENT_NOTES_TEMPLATE.md](DEPLOYMENT_NOTES_TEMPLATE.md) for examples and templates.

#### Step 2.5: View Original Audit Documentation (Optional)

For cards that were created from audit documentation, you can view the original audit report:

```bash
python show_audit_doc.py 0      # Show relevant section
python show_audit_doc.py 0 -f   # Show full document
```

This provides the complete audit findings with full implementation details, code examples, and security analysis.

#### Additional Commands

**Show detailed task information:**
```bash
python show_task_details.py 0   # Full task details
python show_audit_doc.py 0      # Original audit documentation
```

**Show current task mapping:**
```bash
python move_to_uat.py --show-mapping
```

Output:
```
======================================================================
TASK TO TRELLO CARD MAPPING
======================================================================

Task [0] → 🔴 SQL Injection in User Authentication
  Card ID: abc123
  Severity: CRITICAL
  Labels: 🔴 Critical, Backend
  URL: https://trello.com/c/abc123/...

Task [1] → 🟠 Missing CSRF Protection
  Card ID: def456
  Severity: HIGH
  Labels: 🟠 High, Backend
  Status: ✅ Moved to UAT
  URL: https://trello.com/c/def456/...

======================================================================
```

**Show all lists on board:**
```bash
python move_to_uat.py --list-boards
```

**Show summary of tasks:**
```bash
python create_tasks.py --summary
```

### Mapping File

The `task_mapping.json` file stores the relationship between chat task indices and Trello cards:

```json
{
  "0": {
    "card_id": "abc123",
    "card_name": "🔴 CRITICAL: SQL Injection in User Authentication",
    "card_url": "https://trello.com/c/abc123/...",
    "severity": "CRITICAL",
    "labels": ["🔴 Critical", "Backend"],
    "has_checklists": true,
    "moved_to_uat": false
  },
  "1": {
    "card_id": "def456",
    "card_name": "🟠 HIGH: Missing CSRF Protection",
    "card_url": "https://trello.com/c/def456/...",
    "severity": "HIGH",
    "labels": ["🟠 High", "Backend"],
    "has_checklists": false,
    "moved_to_uat": true
  }
}
```

### Complete Example Workflow

```bash
# 1. Import cards from Trello
python import_from_trello.py

# 2. View tasks (optional)
python create_tasks.py

# 3. In Claude Code chat:
#    "Create tasks 0-11 from the Trello import"

# 4. Work through tasks with Claude

# 5. Move completed tasks to UAT
python move_to_uat.py 0
python move_to_uat.py 1
# ... etc

# 6. Check which tasks have been moved
python move_to_uat.py --show-mapping
```

### Board Requirements

Your Trello board must have these lists:
- **To Do** - Source list for importing cards
- **UAT** - Target list for completed tasks

Verify lists exist:
```bash
python move_to_uat.py --list-boards
```

---

## Common Features

Both scripts implement:

### Rate Limiting
- 0.15 second delay between requests (~6-7 requests/second)
- Well under Trello's limit of 300 requests per 10 seconds
- Exponential backoff retry logic for API failures
- Conservative timing prevents rate limit errors

### Label Management
- Automatically creates labels if they don't exist
- Reuses existing labels with matching names
- Color-coded priority/severity system

### Error Handling
- Comprehensive try-catch blocks
- Detailed error messages
- Graceful degradation on failures
- Retry logic for transient errors

## Troubleshooting

### Error: "Missing required environment variables"

**Cause**: `.env` file not configured or missing credentials

**Solution**:
1. Ensure `.env` file exists in the script directory
2. Verify all three variables are set: `TRELLO_API_KEY`, `TRELLO_TOKEN`, `TRELLO_BOARD_ID`
3. Check for typos or extra spaces in variable names

### Error: "Could not find list 'ToDo' on board"

**Cause**: Board doesn't have a list with the configured name

**Solution**:
1. Check your Trello board has a list named "ToDo" (case-sensitive)
2. Or edit `config.json` to match your actual list name

### Error: "401 Unauthorized"

**Cause**: Invalid API credentials

**Solution**:
1. Verify API key and token are correct
2. Regenerate token from [https://trello.com/app-key](https://trello.com/app-key)
3. Ensure no extra spaces or quotes in `.env` file

### Error: "404 Not Found" for board

**Cause**: Invalid board ID or insufficient permissions

**Solution**:
1. Verify board ID matches your Trello board URL
2. Ensure your Trello account has access to the board
3. Check board isn't private or organization-restricted

### Rate Limit Errors (429)

**Cause**: Too many requests to Trello API

**Solution**:
- Script automatically retries with exponential backoff
- If persistent, increase delay in `TrelloClient.create_card()` method

### No vulnerabilities found

**Cause**: Audit documents path incorrect or documents missing

**Solution**:
1. Verify `AUDIT_DOCS_PATH` in `.env` points to correct location
2. Check audit documents exist at that path
3. Ensure documents follow expected markdown format

## Customization

### Changing Severity Order

Edit `config.json`:
```json
{
  "severity_order": ["HIGH", "CRITICAL", "MEDIUM", "LOW"]
}
```

### Customizing Labels

Edit `config.json`:
```json
{
  "labels": {
    "CRITICAL": {"color": "red", "name": "P0 - Critical"},
    "CUSTOM": {"color": "pink", "name": "Custom Label"}
  }
}
```

Available colors: `yellow`, `purple`, `blue`, `red`, `green`, `orange`, `black`, `sky`, `pink`, `lime`

### Changing Target List

Edit `config.json`:
```json
{
  "todo_list_name": "Backlog"
}
```

## Script Architecture

### `AuditParser` Class

Parses markdown audit documents to extract structured vulnerability data.

**Key Methods**:
- `parse_all()`: Parses all audit documents and returns list of findings
- `_parse_document()`: Parses a single markdown file
- `_parse_finding()`: Extracts structured data from a vulnerability section

**Extracted Fields**:
- `title`, `severity`, `cwe`, `cvss`, `locations`
- `description`, `impact`, `recommendation`, `priority`
- `code_snippets`, `testing_steps`, `references`

### `TrelloClient` Class

Handles all Trello API interactions with retry logic and rate limiting.

**Key Methods**:
- `create_card()`: Creates a card with rich description
- `ensure_labels()`: Creates or retrieves board labels
- `add_label_to_card()`: Applies labels to cards
- `_request_with_retry()`: Handles API calls with exponential backoff

## File Structure

```
scripts/trello-import/
├── parse_audits.py                   # Export audit findings to Trello
├── parse_testing_tasks.py            # Export testing tasks to Trello
├── import_from_trello.py             # Import cards from Trello
├── create_tasks.py                   # Display tasks for chat creation
├── show_task_details.py              # Show detailed task info with remediation
├── show_audit_doc.py                 # Display original audit documentation
├── move_to_uat.py                    # Move completed tasks to UAT (with notes support)
├── generate_deployment_notes.py      # Generate deployment notes from templates
├── requirements.txt                  # Python dependencies
├── .env.example                      # Environment variable template
├── .env                              # Your credentials (git-ignored)
├── config.json                       # Board/label configuration
├── task_mapping.json                 # Task to card mapping (generated)
├── DEPLOYMENT_NOTES_TEMPLATE.md      # Template and examples for deployment notes
├── DEPLOYMENT_WORKFLOW.md            # Complete workflow documentation
├── README.md                         # This file
└── QUICK_START.md                    # Quick reference guide
```

## Security Notes

- **Never commit** `.env` file to version control
- Keep API credentials secure and private
- Rotate tokens if compromised
- Use environment-specific boards for testing

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review Trello API documentation: [https://developer.atlassian.com/cloud/trello/rest/](https://developer.atlassian.com/cloud/trello/rest/)
3. Verify audit document formatting matches expected structure

## Version

- **Script Version**: 1.0
- **Last Updated**: 2025-12-23
- **Python**: 3.7+
- **Dependencies**: requests 2.31.0, python-dotenv 1.0.0

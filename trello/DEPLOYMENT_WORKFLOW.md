# Enhanced Deployment Workflow

## Overview

This document describes the enhanced workflow for managing tasks from Trello through completion and deployment to UAT, with consistent deployment documentation.

## Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Trello Board: Cyber Security                    │
├─────────────────────────────────────────────────────────────────────┤
│  To Do List              │  UAT List                                 │
│  ┌─────────────────┐    │  ┌─────────────────┐                     │
│  │ Task 0: SQL Inj │    │  │ Task 1: CSRF    │                     │
│  │ Task 1: CSRF    │    │  │ + Deployment    │                     │
│  │ Task 2: XSS     │    │  │   Notes         │                     │
│  └─────────────────┘    │  └─────────────────┘                     │
└─────────────────────────────────────────────────────────────────────┘
           │                              ▲
           │ import_from_trello.py        │ move_to_uat.py
           │                              │ + deployment notes
           ▼                              │
┌─────────────────────────────────────────────────────────────────────┐
│                      Claude Code Chat Session                        │
├─────────────────────────────────────────────────────────────────────┤
│  📋 Task 0: SQL Injection [completed]                               │
│  📋 Task 1: CSRF Protection [in_progress]                           │
│  📋 Task 2: XSS Prevention [pending]                                │
└─────────────────────────────────────────────────────────────────────┘
           │                              ▲
           │ Work on task                 │
           ▼                              │
┌─────────────────────────────────────────────────────────────────────┐
│                     Deployment Documentation                         │
├─────────────────────────────────────────────────────────────────────┤
│  generate_deployment_notes.py                                       │
│  ├── Templates                                                       │
│  ├── Examples (CORS, Migration, etc.)                               │
│  └── Custom notes                                                    │
└─────────────────────────────────────────────────────────────────────┘
```

## Complete Workflow

### 1. Import Tasks from Trello

```bash
cd scripts/trello-import
source venv/bin/activate
python import_from_trello.py
```

**What happens:**
- Fetches all cards from "To Do" list
- Creates `task_mapping.json` (task index → card ID)
- Generates `IMPORTED_TASKS.md` for Claude

**Output:**
```
✅ Found 12 cards
💾 Saved mapping to task_mapping.json
📝 Exported tasks to IMPORTED_TASKS.md
```

### 2. Create Tasks in Claude Code

**Attach** `IMPORTED_TASKS.md` to chat and say:
```
Read IMPORTED_TASKS.md and create tasks for all items
```

Claude creates tasks 0-11 matching the Trello cards.

### 3. Work on Task

```bash
# View task details
python show_task_details.py 0

# View original audit documentation
python show_audit_doc.py 0
```

In chat:
```
Let's work on task 0 - fix the SQL injection in AuthController.php
```

Claude reads the files, implements the fix, and writes tests.

### 4. Generate Deployment Notes

**After completing the task**, generate deployment documentation:

#### Option A: Use Template
```bash
python generate_deployment_notes.py --template > deployment_notes.md
# Edit deployment_notes.md with specific steps
```

#### Option B: Use Example
```bash
# For CORS configuration changes
python generate_deployment_notes.py --example CORS > deployment_notes.md

# For mass assignment protection
python generate_deployment_notes.py --example MassAssignment > deployment_notes.md

# For database migrations
python generate_deployment_notes.py --example Migration > deployment_notes.md
```

#### Option C: Ask Claude
```
Generate deployment notes for task 0 covering:
- Environment variable changes needed
- Commands to run
- Testing checklist
- Rollback plan
```

Claude generates notes following the template structure.

### 5. Move to UAT with Deployment Notes

```bash
# Move with deployment notes from file
python move_to_uat.py 0 --notes-file deployment_notes.md

# Or move with inline notes
python move_to_uat.py 0 --notes "Update CORS_ALLOWED_ORIGINS in .env and run php artisan config:cache"
```

**What happens:**
- Moves card from "To Do" to "UAT" list
- Adds deployment notes as a comment on the Trello card
- Updates `task_mapping.json` with `moved_to_uat: true`

**Output:**
```
🔍 Finding UAT list...
📤 Moving card to UAT: SQL Injection in User Authentication
📝 Adding deployment notes...
✅ Successfully moved to UAT!
✅ Deployment notes added!
   Card URL: https://trello.com/c/abc123/...
```

### 6. UAT Testing

The QA team:
1. Opens Trello card in UAT list
2. Reads deployment notes comment
3. Follows deployment steps for staging environment
4. Works through testing checklist
5. Reports issues or approves for production

## Deployment Notes Structure

Every deployment should include:

### 1. Deployment Steps
- Configuration changes (.env, config files)
- Database changes (migrations, seeders)
- Dependencies (composer, npm)
- Build/deploy commands
- Cache clearing

### 2. Testing Checklist
- Core functionality verification
- Edge case testing
- Security validation
- Environment-specific testing
- Log monitoring

### 3. Environment-Specific Notes
- Production configuration
- Staging configuration
- Local development setup

### 4. Rollback Plan
- Steps to undo changes
- Database rollback procedures
- Config restoration

## Example: Complete Task Flow

### Task: Fix CORS Configuration

**1. Import and Create Task**
```bash
python import_from_trello.py
# In chat: "Read IMPORTED_TASKS.md and create tasks"
```

**2. Work on Task**
```
User: Let's fix task 5 - the CORS configuration issue
Claude: [Reads config/cors.php, updates configuration, creates test]
```

**3. Generate Deployment Notes**
```bash
python generate_deployment_notes.py --example CORS > cors_deployment.md
```

**4. Review and Edit Notes**
```markdown
## Deployment Steps

1. **Update .env file in each environment:**

   **Production:**
   ```bash
   CORS_ALLOWED_ORIGINS=https://app.avionexus.com,https://verify.avionexus.com
   ```

   **Staging:**
   ```bash
   CORS_ALLOWED_ORIGINS=https://staging.avionexus.com
   ```

2. **Clear config cache:**
   ```bash
   php artisan config:clear
   php artisan config:cache
   ```

## Testing Checklist
- [ ] Frontend can access API
- [ ] Cookies sent correctly
- [ ] No CORS errors in console
- [ ] Login/logout flows work
- [ ] Monitor logs for errors

## Rollback Plan
If issues occur:
1. Revert .env changes
2. Run `php artisan config:clear && php artisan config:cache`
```

**5. Move to UAT**
```bash
python move_to_uat.py 5 --notes-file cors_deployment.md
```

**6. QA Tests in Staging**
QA team follows the checklist in the Trello card comment.

## Benefits

### For Development Team
- ✅ Consistent deployment documentation
- ✅ Clear testing requirements
- ✅ Rollback plans always included
- ✅ Environment-specific guidance
- ✅ Automated workflow reduces manual errors

### For QA Team
- ✅ Clear deployment steps
- ✅ Comprehensive testing checklist
- ✅ Environment-specific configurations
- ✅ All info in Trello card
- ✅ No need to hunt for documentation

### For DevOps Team
- ✅ Consistent deployment procedures
- ✅ Clear rollback instructions
- ✅ Environment-specific configs documented
- ✅ Reduces deployment failures

## Scripts Reference

| Script | Purpose |
|--------|---------|
| `import_from_trello.py` | Import cards from Trello "To Do" list |
| `create_tasks.py` | Display imported tasks |
| `show_task_details.py` | Show detailed task info |
| `show_audit_doc.py` | Show original audit documentation |
| `generate_deployment_notes.py` | Generate deployment notes from templates |
| `move_to_uat.py` | Move completed task to UAT with notes |

## Available Templates/Examples

| Template/Example | Use Case |
|------------------|----------|
| `--template` | Blank template for custom notes |
| `--example CORS` | CORS configuration changes |
| `--example MassAssignment` | Code-only security fixes |
| `--example Migration` | Database migrations |

## Claude Integration

Claude can help with:

1. **Generate deployment notes:**
   ```
   User: Generate deployment notes for task 3
   Claude: [Analyzes changes, generates notes following template]
   ```

2. **Move to UAT:**
   ```
   User: Move task 3 to UAT with the deployment notes
   Claude: [Runs move_to_uat.py with notes]
   ```

3. **Review notes:**
   ```
   User: Review the deployment notes for task 3
   Claude: [Reads notes, suggests improvements]
   ```

## Best Practices

### Always Include
- ✅ Specific configuration changes
- ✅ Commands to run
- ✅ Testing checklist
- ✅ Environment-specific notes
- ✅ Rollback plan

### Never Skip
- ❌ Testing steps
- ❌ Rollback procedures
- ❌ Environment differences
- ❌ Security considerations

### Keep Consistent
- Use templates for similar changes
- Follow the same structure
- Include all sections
- Be specific, not vague

## Troubleshooting

**Notes too long for Trello:**
- Break into multiple comments
- Link to external documentation
- Summarize in first comment

**Forgot to add notes:**
```bash
# Can add notes to already-moved cards
python move_to_uat.py 0 --notes-file additional_notes.md
```

**Need to regenerate notes:**
```bash
# Use examples as starting point
python generate_deployment_notes.py --example CORS > new_notes.md
# Edit as needed
```

## Future Enhancements

Potential improvements:
- Auto-generate notes from git diff
- Integration with CI/CD pipelines
- Deployment checklist validation
- Automatic rollback scripts
- Environment-specific templates

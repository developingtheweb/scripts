# Imported Trello Tasks
**Source:** Trello Board - Cyber Security
**Total Tasks:** 5
**Import Date:** Generated from import_from_trello.py

---
## Summary by Severity

- 🔴 **CRITICAL:** 2 tasks
- 🟠 **HIGH:** 2 tasks
- 🟡 **MEDIUM:** 1 tasks

---
## Task List

**Instructions for Claude:**
Please create tasks for each of the following items. Each task should use the task number as reference (e.g., Task 0, Task 1).

### Task 0: 🔴 CRITICAL-01: Permanently Valid Tokens Stored in XSS-Accessible localStorage

- **Severity:** CRITICAL
- **Labels:** 🔴 Critical, Backend
- **Trello URL:** https://trello.com/c/6heyD7ie/166-%F0%9F%94%B4-critical-critical-01-permanently-valid-tokens-stored-in-xss-accessible-localstorage

### Task 1: 🔴 CRITICAL-02: Secure Flight Credentials in URL Query Parameters

- **Severity:** CRITICAL
- **Labels:** 🔴 Critical, Backend
- **Trello URL:** https://trello.com/c/fcZ9oxIe/167-%F0%9F%94%B4-critical-critical-02-secure-flight-credentials-in-url-query-parameters

### Task 2: 🟠 HIGH-01: Sanctum Token Expiration Not Configured

- **Severity:** HIGH
- **Labels:** 🟠 High, Backend
- **Trello URL:** https://trello.com/c/RiOEXKxK/168-%F0%9F%9F%A0-high-high-01-sanctum-token-expiration-not-configured

### Task 3: 🟠 HIGH-02: No Rate Limiting on Authentication or Secure Endpoints

- **Severity:** HIGH
- **Labels:** 🟠 High, Backend
- **Trello URL:** https://trello.com/c/W4YgZ6RN/169-%F0%9F%9F%A0-high-high-02-no-rate-limiting-on-authentication-or-secure-endpoints

### Task 4: 🟡 MEDIUM-01: Unreliable Tab-Close Logout with Permanent Tokens

- **Severity:** MEDIUM
- **Labels:** 🟡 Medium, Backend
- **Trello URL:** https://trello.com/c/6wFRJYr3/170-%F0%9F%9F%A1-medium-medium-01-unreliable-tab-close-logout-with-permanent-tokens

---

## Usage Instructions

After Claude creates the tasks:

1. View details for any task: `python show_task_details.py <N>`
2. View audit documentation: `python show_audit_doc.py <N>`
3. Work on the task with Claude
4. Move to UAT when complete: `python move_to_uat.py <N>`

#!/usr/bin/env python3
"""
Generate Deployment Notes
=========================

Helper script to generate deployment/testing notes from a standard template.
Can be used by Claude or manually to create consistent deployment documentation.

Usage:
    python generate_deployment_notes.py                    # Interactive mode
    python generate_deployment_notes.py --template         # Show template
    python generate_deployment_notes.py --example CORS     # Show CORS example
"""

import sys
from pathlib import Path


def get_template() -> str:
    """Get the deployment notes template."""
    return """## Deployment Steps

1. **Configuration Changes:**
   - [List any .env variables to update]
   - [Config files to modify]
   - [Feature flags to toggle]

2. **Database Changes:**
   - [Migrations to run: php artisan migrate]
   - [Seeders to execute]
   - [Data transformations needed]

3. **Dependencies:**
   - [New packages: composer require/npm install]
   - [Version updates required]

4. **Build/Deploy Commands:**
   ```bash
   # Clear caches
   php artisan config:clear
   php artisan cache:clear
   php artisan config:cache

   # Restart services if needed
   # php artisan queue:restart
   ```

## Testing Checklist

- [ ] Verify core functionality works
- [ ] Test edge cases
- [ ] Check error handling
- [ ] Verify security measures
- [ ] Test across different environments
- [ ] Monitor logs for errors
- [ ] Performance testing (if applicable)

## Environment-Specific Notes

### Production
- [Specific production configuration]
- [Production-only testing requirements]

### Staging
- [Staging-specific configuration]
- [Staging test data requirements]

### Local Development
- [Local setup instructions]
- [Test data for local testing]

## Rollback Plan

- [Steps to rollback if issues occur]
- [Database rollback: php artisan migrate:rollback]
- [Config rollback instructions]
"""


def get_cors_example() -> str:
    """Get the CORS configuration example."""
    return """## Deployment Steps

1. **Update .env file in each environment:**

   **Production:**
   ```bash
   CORS_ALLOWED_ORIGINS=https://app.avionexus.com,https://verify.avionexus.com
   ```

   **Staging:**
   ```bash
   CORS_ALLOWED_ORIGINS=https://staging.avionexus.com
   ```

   **Local Development:**
   ```bash
   CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
   ```

2. **Clear config cache:**
   ```bash
   php artisan config:clear
   php artisan config:cache
   ```

## Testing Checklist

- [ ] Frontend applications can still access the API
- [ ] Cookies/credentials are sent correctly
- [ ] No CORS errors in browser console
- [ ] Monitor application logs for CORS-related errors
- [ ] Test login/logout flows
- [ ] Verify protected API endpoints work

## Environment-Specific Notes

### Production
- Must include all production frontend domains
- Test from actual production URLs
- Check CloudFront/CDN configurations

### Staging
- Verify staging frontend URL is correct
- Test with staging database

### Local Development
- May need multiple localhost ports for different frameworks
- Vite usually runs on :5173
- Create React App usually runs on :3000

## Rollback Plan

If CORS issues occur:
1. Revert .env changes to previous values
2. Run `php artisan config:clear && php artisan config:cache`
3. Restart web server if needed
"""


def get_mass_assignment_example() -> str:
    """Get the mass assignment protection example."""
    return """## Deployment Steps

1. **No configuration changes required** - code changes only

2. **Run tests to verify:**
   ```bash
   php artisan test --filter=UserMassAssignmentTest
   ```

## Testing Checklist

- [ ] Run full test suite: `php artisan test`
- [ ] Verify user registration still works
- [ ] Check that admin user creation is restricted
- [ ] Test user profile updates
- [ ] Verify KYC/Persona integration still works

## Environment-Specific Notes

### All Environments
- No environment-specific changes needed
- Code-level security enhancement only

## Rollback Plan

This is a security fix - rollback not recommended unless critical regression found.
If needed:
1. Git revert the commit
2. Run tests to verify rollback
"""


def get_database_migration_example() -> str:
    """Get database migration example."""
    return """## Deployment Steps

1. **Backup database before migration:**
   ```bash
   php artisan db:backup  # If backup command exists
   # Or manual mysqldump
   ```

2. **Run migrations:**
   ```bash
   php artisan migrate
   ```

3. **Verify migration:**
   ```bash
   php artisan migrate:status
   ```

4. **Clear caches:**
   ```bash
   php artisan config:clear
   php artisan cache:clear
   php artisan config:cache
   ```

## Testing Checklist

- [ ] Verify all migrations ran successfully
- [ ] Check new table/column exists
- [ ] Test application features using migrated schema
- [ ] Verify no foreign key constraint errors
- [ ] Check indexes are created correctly
- [ ] Monitor database performance
- [ ] Test rollback in staging first

## Environment-Specific Notes

### Production
- Schedule during maintenance window
- Monitor database connection pool
- Have DBA review migration before running

### Staging
- Test migration AND rollback
- Verify with production-like data volume

### Local Development
- Fresh migration: `php artisan migrate:fresh`
- Seed test data: `php artisan db:seed`

## Rollback Plan

1. **Rollback migration:**
   ```bash
   php artisan migrate:rollback --step=1
   ```

2. **Verify rollback:**
   ```bash
   php artisan migrate:status
   ```

3. **Clear caches:**
   ```bash
   php artisan config:clear && php artisan cache:clear
   ```

4. **If data corruption occurred:**
   - Restore from backup
   - Contact DBA for assistance
"""


def show_examples():
    """Show all available examples."""
    print("\n" + "=" * 70)
    print("AVAILABLE EXAMPLES")
    print("=" * 70)
    print("\n1. CORS Configuration Fix")
    print("   python generate_deployment_notes.py --example CORS")
    print("\n2. Mass Assignment Protection")
    print("   python generate_deployment_notes.py --example MassAssignment")
    print("\n3. Database Migration")
    print("   python generate_deployment_notes.py --example Migration")
    print("\n" + "=" * 70)


def main():
    """Main execution."""
    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == '--template':
            print(get_template())
            return

        if command == '--example':
            if len(sys.argv) < 3:
                show_examples()
                return

            example_type = sys.argv[2].lower()

            if example_type in ['cors', 'cors-config', 'cors-configuration']:
                print(get_cors_example())
            elif example_type in ['mass', 'mass-assignment', 'massassignment']:
                print(get_mass_assignment_example())
            elif example_type in ['migration', 'db-migration', 'database']:
                print(get_database_migration_example())
            else:
                print(f"❌ Unknown example: {example_type}")
                show_examples()
            return

        if command == '--help':
            print(__doc__)
            return

    # Interactive mode
    print("\n" + "=" * 70)
    print("GENERATE DEPLOYMENT NOTES")
    print("=" * 70)
    print("\nWhat type of deployment notes do you need?\n")
    print("1. Show blank template")
    print("2. CORS Configuration example")
    print("3. Mass Assignment Protection example")
    print("4. Database Migration example")
    print("5. Exit")

    choice = input("\nEnter choice (1-5): ").strip()

    if choice == '1':
        print("\n" + "=" * 70)
        print("DEPLOYMENT NOTES TEMPLATE")
        print("=" * 70)
        print(get_template())
    elif choice == '2':
        print("\n" + "=" * 70)
        print("CORS CONFIGURATION EXAMPLE")
        print("=" * 70)
        print(get_cors_example())
    elif choice == '3':
        print("\n" + "=" * 70)
        print("MASS ASSIGNMENT PROTECTION EXAMPLE")
        print("=" * 70)
        print(get_mass_assignment_example())
    elif choice == '4':
        print("\n" + "=" * 70)
        print("DATABASE MIGRATION EXAMPLE")
        print("=" * 70)
        print(get_database_migration_example())
    elif choice == '5':
        print("Exiting...")
        return
    else:
        print("❌ Invalid choice")

    print("\n" + "=" * 70)
    print("\n💡 Copy the output above and save to a file, then use:")
    print("   python move_to_uat.py <task_index> --notes-file <filename>")
    print("=" * 70)


if __name__ == '__main__':
    main()

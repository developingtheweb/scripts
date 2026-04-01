# Deployment & Testing Notes Template

Use this template when moving tasks to UAT to ensure consistent deployment documentation.

## Template Structure

```markdown
## Deployment Steps

1. **Configuration Changes:**
   - Environment variables to update
   - Config files to modify
   - Any feature flags to toggle

2. **Database Changes:**
   - Migrations to run
   - Seeders to execute
   - Data transformations needed

3. **Dependencies:**
   - New packages installed
   - Version updates required

4. **Build/Deploy Commands:**
   - Commands to run
   - Cache clearing needed
   - Service restarts required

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
- Specific production configuration
- Production-only testing requirements

### Staging
- Staging-specific configuration
- Staging test data requirements

### Local Development
- Local setup instructions
- Test data for local testing

## Rollback Plan

- Steps to rollback if issues occur
- Database rollback procedures
- Config rollback instructions
```

## Example: CORS Configuration Fix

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
```

## Example: Mass Assignment Protection

```markdown
## Deployment Steps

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
```

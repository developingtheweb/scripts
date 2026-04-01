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

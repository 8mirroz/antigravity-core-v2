# Security Rules

## 1. Secrets Management
- **NEVER** commit secrets to Git.
- Use `.env` files for local development.
- Add `.env` to `.gitignore` immediately.
- Use `git-secrets` or similar to scan before push.

## 2. API Security
- **HTTPS** everywhere (enforced by HSTS).
- **CORS**: Strict allowlist for domains.
- **Rate Limiting**: Implement token bucket on all public endpoints.
- **Input Validation**: Validate ALL inputs (Zod/Pydantic) before processing.

## 3. Telegram Specifics
- **Validate `initData`**: MUST verify hash signature on backend using Bot Token.
- **Never trust client-side data**: `initDataUnsafe` is for UI display ONLY.
- **Web App**: Use `https` URLs only.

## 4. Authentication
- Prefer **JWT** (short-lived) + Refresh Token (httpOnly cookie).
- **Session Management**: Secure, httpOnly, SameSite=Strict cookies.
- **Bot**: Use Telegram user ID whitelist for admin commands.

## 5. Data Protection
- **PII**: Minimize collection.
- **Logs**: Sanitize logs (remove emails, tokens, passwords).
- **Database**: Encrypt sensitive columns at rest.

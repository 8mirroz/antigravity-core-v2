#!/bin/bash
# EMERGENCY SECURITY REMEDIATION - Execute immediately
# Estimated time: 30 minutes

set -e

REPO_ROOT="/Users/user/antigravity-core"
cd "$REPO_ROOT"

echo "🚨 ANTIGRAVITY SECURITY REMEDIATION"
echo "===================================="
echo ""

# Step 1: Backup current state
echo "📦 Step 1/6: Creating backup..."
BACKUP_DIR="$HOME/.antigravity-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP_DIR"
cp .env "$BACKUP_DIR/.env.backup" 2>/dev/null || echo "No .env to backup"
echo "✅ Backup created: $BACKUP_DIR"
echo ""

# Step 2: Verify .gitignore
echo "🔒 Step 2/6: Securing .gitignore..."
if ! grep -q "^\.env$" .gitignore; then
    echo ".env" >> .gitignore
    echo "✅ Added .env to .gitignore"
else
    echo "✅ .env already in .gitignore"
fi
echo ""

# Step 3: Remove exposed secrets from .env
echo "🔑 Step 3/6: Sanitizing .env file..."
if [ -f .env ]; then
    # Create sanitized version
    grep -v "STITCH_API_KEY=AQ\." .env > .env.tmp || true
    mv .env.tmp .env
    echo "✅ Removed hardcoded STITCH_API_KEY"
    echo "⚠️  ACTION REQUIRED: Revoke key AQ.Ab8RN6JdUl49LOxugYH7zYAwX4ZU7AW8A94AoourNnKAlorFbA"
    echo "⚠️  Generate new key and add to .env manually"
else
    echo "ℹ️  No .env file found"
fi
echo ""

# Step 4: Install git-secrets (if available)
echo "🛡️  Step 4/6: Installing git-secrets..."
if command -v git-secrets &> /dev/null; then
    git secrets --install --force 2>/dev/null || true
    git secrets --register-aws 2>/dev/null || true
    git secrets --add 'STITCH_API_KEY=.*' 2>/dev/null || true
    git secrets --add 'OPENROUTER_API_KEY=.*' 2>/dev/null || true
    git secrets --add '[A-Za-z0-9+/]{40,}' 2>/dev/null || true
    echo "✅ git-secrets configured"
else
    echo "⚠️  git-secrets not installed. Install with: brew install git-secrets"
fi
echo ""

# Step 5: Check for other exposed secrets
echo "🔍 Step 5/6: Scanning for other secrets..."
SECRETS_FOUND=0
if grep -r "api_key.*=.*[A-Za-z0-9]{20,}" --include="*.py" --include="*.ts" --include="*.js" --exclude-dir=node_modules . 2>/dev/null | grep -v ".example" | grep -v "test_" | head -5; then
    SECRETS_FOUND=1
    echo "⚠️  Potential secrets found above - review manually"
else
    echo "✅ No additional secrets detected"
fi
echo ""

# Step 6: Create security checklist
echo "📋 Step 6/6: Creating security checklist..."
cat > SECURITY_CHECKLIST.md << 'CHECKLIST'
# Security Remediation Checklist

## Immediate Actions (Complete within 24 hours)
- [ ] Revoke exposed STITCH_API_KEY via provider dashboard
- [ ] Generate new STITCH_API_KEY and store in password manager
- [ ] Update .env with new key (never commit)
- [ ] Verify .gitignore blocks .env
- [ ] Run: git log --all --full-history -- .env (check if .env was ever committed)
- [ ] If .env was committed: git filter-repo --path .env --invert-paths

## Short-term Actions (Complete within 1 week)
- [ ] Review all API keys in .env.example
- [ ] Rotate GITHUB_PERSONAL_ACCESS_TOKEN if exposed
- [ ] Rotate OPENROUTER_API_KEY if exposed
- [ ] Install git-secrets: brew install git-secrets
- [ ] Add pre-commit hook for secret scanning
- [ ] Review MCP filesystem server path validation
- [ ] Add environment variable whitelist to model_router.py

## Medium-term Actions (Complete within 1 month)
- [ ] Implement MCP rate limiting
- [ ] Add API versioning to all contracts
- [ ] Consolidate routing layers (remove legacy)
- [ ] Schedule external security audit
- [ ] Set up automated security scanning in CI/CD

## Verification
- [ ] Run: python repos/packages/agent-os/scripts/swarmctl.py doctor
- [ ] Run: python repos/packages/agent-os/scripts/swarmctl.py smoke
- [ ] Verify no secrets in git history
- [ ] Test MCP path traversal protection
CHECKLIST

echo "✅ Checklist created: SECURITY_CHECKLIST.md"
echo ""

# Summary
echo "=========================================="
echo "✅ REMEDIATION SCRIPT COMPLETE"
echo "=========================================="
echo ""
echo "📊 Summary:"
echo "  - Backup created: $BACKUP_DIR"
echo "  - .gitignore updated"
echo "  - .env sanitized"
echo "  - git-secrets configured (if available)"
echo "  - Security checklist created"
echo ""
echo "⚠️  CRITICAL NEXT STEPS:"
echo "  1. Revoke exposed STITCH_API_KEY immediately"
echo "  2. Generate new key and update .env"
echo "  3. Review SECURITY_CHECKLIST.md"
echo "  4. Run: python repos/packages/agent-os/scripts/swarmctl.py doctor"
echo ""
echo "📖 Full audit report: STRUCTURAL_SECURITY_AUDIT_2026-03-11.md"
echo "📖 Remediation roadmap: REMEDIATION_ROADMAP_2026-03-11.md"
echo "📖 Machine-readable summary: audit_summary.json"
echo ""

exit 0

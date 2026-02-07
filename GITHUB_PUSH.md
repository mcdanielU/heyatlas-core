# Pushing HeyAtlas Core to GitHub

## Step 1: Create Private Repository on GitHub

1. Go to https://github.com/new
2. Repository name: `heyatlas-core`
3. Description: "AI Executive Assistant for Travel - Autonomous booking with phone-calling capabilities"
4. ✅ **Private** (very important!)
5. ❌ Don't initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

---

## Step 2: Push Local Code to GitHub

Open your terminal in the `heyatlas-core` directory and run:

```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Create first commit
git commit -m "Initial commit: Complete skeleton architecture

- API Gateway with service routing
- Trip Service with DeepSeek integration skeleton
- Booking Service with Retell AI integration skeleton
- PostgreSQL database with core tables
- Redis for caching and message queue
- Docker Compose for local development
- Shared models and utilities
- Comprehensive setup scripts and documentation"

# Add GitHub remote (replace with your actual repo URL)
git branch -M main
git remote add origin https://github.com/mcdanielU/heyatlas-core.git

# Push to GitHub
git push -u origin main
```

---

## Step 3: Verify

1. Visit: https://github.com/mcdanielU/heyatlas-core
2. Confirm:
   - Repository is **Private** (lock icon)
   - All files are present
   - README.md displays correctly

---

## Step 4: Add .env to .gitignore (SECURITY)

Your `.env` files contain API keys and should **NEVER** be committed to Git.

Verify this is in your `.gitignore`:

```bash
# Check if .env is ignored
cat .gitignore | grep ".env"

# Should see:
# .env
# .env.local
# *.env
```

✅ You're safe! These files are already in `.gitignore`

---

## Step 5: Set Up GitHub Secrets (For Future CI/CD)

When you're ready to deploy:

1. Go to: https://github.com/mcdanielU/heyatlas-core/settings/secrets/actions
2. Add these secrets:
   - `DEEPSEEK_API_KEY`
   - `RETELL_API_KEY`
   - `DATABASE_URL` (for production)

---

## Working with Git

### Daily Workflow

```bash
# Pull latest changes (if working on multiple machines)
git pull

# Check what changed
git status

# Add specific files
git add services/trip-service/main.py

# Or add everything
git add .

# Commit with message
git commit -m "Implement DeepSeek itinerary generation"

# Push to GitHub
git push
```

### Creating Branches (For Features)

```bash
# Create and switch to new branch
git checkout -b feature/deepseek-integration

# Make changes, commit
git add .
git commit -m "Add DeepSeek API integration"

# Push branch
git push -u origin feature/deepseek-integration

# Merge back to main (after testing)
git checkout main
git merge feature/deepseek-integration
git push
```

### Useful Commands

```bash
# View commit history
git log --oneline

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Discard all local changes
git reset --hard HEAD

# View remote URL
git remote -v

# Clone on another machine
git clone https://github.com/mcdanielU/heyatlas-core.git
```

---

## Important Reminders

### ✅ DO:
- Commit frequently with clear messages
- Push after every working feature
- Use branches for experimental features
- Keep `.gitignore` updated

### ❌ DON'T:
- Commit `.env` files (API keys!)
- Commit `node_modules/` or `__pycache__/`
- Push directly to main without testing
- Commit database files or logs

---

## Repo Organization

```
heyatlas-core/
├── .git/                  # Git metadata (hidden)
├── .gitignore            # Files to ignore
├── README.md             # Main documentation
├── QUICKSTART.md         # Setup guide
├── docker-compose.yml    # Container orchestration
├── setup.sh              # Automated setup
├── .env.example          # Environment template
├── services/             # Microservices
│   ├── gateway/
│   ├── trip-service/
│   └── booking-service/
├── shared/               # Shared code
├── infrastructure/       # Database, configs
└── tests/                # Coming soon
```

---

**Your code is now safely backed up and version controlled. Let's build! 🚀**

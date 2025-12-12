# Git Push Instructions for Your Repository

## Current Status
- **Current Remote**: `https://github.com/megagonlabs/ditto.git` (original Ditto repo)
- **Branch**: `master`
- **Files Staged**: Many new files and modifications ready to commit

## Steps to Push to Your GitHub Repository

### Step 1: Get Your GitHub Repository URL
Your GitHub repository URL should look like one of these:
- `https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git` (HTTPS)
- `git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git` (SSH)

### Step 2: Update or Add Remote

#### Option A: Change Existing Remote (Recommended if you want to replace origin)
```bash
# Remove current remote
git remote remove origin

# Add your new remote
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Verify
git remote -v
```

#### Option B: Add New Remote (Keep original, add yours as "myrepo")
```bash
# Add your repository as a new remote
git remote add myrepo https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Verify
git remote -v
```

### Step 3: Commit Your Changes
```bash
# Commit all staged files
git commit -m "Add Ditto training improvements, supplier datasets, and sparse dataset handling"

# Or if you want a more detailed message:
git commit -m "Major updates:
- Added supplier dataset training and evaluation
- Implemented sparse dataset handling with class weighting
- Added CSV to Ditto format conversion scripts
- Created comprehensive documentation
- Added visualization and LaTeX report generation
- Fixed AdamW import and NLTK stopwords issues"
```

### Step 4: Push to Your Repository

#### If you changed the origin (Option A):
```bash
# Push to your repository
git push -u origin master

# Or if your default branch is 'main':
git push -u origin master:main
```

#### If you added a new remote (Option B):
```bash
# Push to your new remote
git push -u myrepo master

# Or if your default branch is 'main':
git push -u myrepo master:main
```

### Step 5: Handle Large Files (if needed)

If you have large files (like model checkpoints), you might want to:

1. **Add to .gitignore** (recommended for model files):
```bash
# Add to .gitignore
echo "checkpoints/*.pt" >> .gitignore
echo "*.pyc" >> .gitignore
echo "__pycache__/" >> .gitignore

# Remove from staging
git reset HEAD checkpoints/
git reset HEAD ditto_light/__pycache__/
```

2. **Or use Git LFS** for large files:
```bash
git lfs install
git lfs track "*.pt"
git add .gitattributes
```

## Quick Command Summary

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your actual GitHub details:

```bash
# 1. Update remote
git remote set-url origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# 2. Commit
git commit -m "Add Ditto improvements and supplier datasets"

# 3. Push
git push -u origin master
```

## Troubleshooting

### If you get "repository not found" error:
- Make sure the repository exists on GitHub
- Check that you have write access to the repository
- Verify the URL is correct

### If you get authentication errors:
- For HTTPS: You may need a Personal Access Token instead of password
- For SSH: Make sure your SSH key is added to GitHub

### If you want to push to a different branch:
```bash
# Create and switch to new branch
git checkout -b main

# Push to new branch
git push -u origin main
```

## Important Notes

⚠️ **Before pushing**, consider:
1. **Model checkpoints** (`checkpoints/*.pt`) are large - consider using `.gitignore` or Git LFS
2. **Cache files** (`__pycache__/`, `*.pyc`) should be in `.gitignore`
3. **Sensitive data** - Make sure no API keys or passwords are in your files
4. **Large datasets** - Consider if you want to push the CSV files or use Git LFS


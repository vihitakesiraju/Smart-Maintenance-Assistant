# Quick Fix for Node.js Version Issue

## Problem
Node.js v12.16.3 is too old. Vite requires Node.js 18+.

## Quick Solution

### Step 1: Load nvm and Install Node.js 18

Run these commands in your terminal:

```bash
# Load nvm
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"

# Install Node.js 18 (LTS)
nvm install 18

# Use Node.js 18
nvm use 18

# Verify installation
node --version  # Should show v18.x.x or higher
```

### Step 2: Reinstall Dependencies

```bash
cd "/Users/vihitakesiraju/Documents/Smart Maintenance Assistant/Smart-Maintenance-Assistant/frontend"
rm -rf node_modules package-lock.json
npm install
```

### Step 3: Run the Dev Server

```bash
npm run dev
```

## Make nvm Load Automatically

Add these lines to your `~/.zshrc` (or `~/.bashrc` if using bash):

```bash
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"  # This loads nvm
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"  # This loads nvm bash_completion
```

Then restart your terminal or run:
```bash
source ~/.zshrc
```

## Alternative: Install Node.js Directly

If you prefer not to use nvm, download and install Node.js 18+ from:
https://nodejs.org/

Then follow steps 2 and 3 above.


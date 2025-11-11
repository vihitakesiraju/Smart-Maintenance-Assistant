# Frontend Setup Instructions

## Problem
You're getting `ERR_REQUIRE_ESM` error because Node.js v12.16.3 is too old. Vite requires Node.js 18+.

## Solution

You have nvm installed with Node.js 18 LTS available. You just need to switch to it.

### Quick Fix (Run these commands):

```bash
cd "/Users/vihitakesiraju/Documents/Smart Maintenance Assistant/Smart-Maintenance-Assistant/frontend"

# Load nvm and switch to Node.js 18
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
nvm use 18

# Verify Node.js version (should show v18.x.x)
node --version

# Install dependencies
npm install

# Run the dev server
npm run dev
```

### Or use the setup script:

```bash
cd "/Users/vihitakesiraju/Documents/Smart Maintenance Assistant/Smart-Maintenance-Assistant/frontend"
./setup-node.sh
npm run dev
```

## Make nvm Load Automatically

To avoid having to load nvm every time, add these lines to your `~/.zshrc`:

```bash
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"
```

Then restart your terminal or run:
```bash
source ~/.zshrc
```

## Verify Everything Works

After switching to Node.js 18:

```bash
node --version  # Should show v18.x.x or higher
npm --version   # Should show v9.x.x or higher
npm run dev     # Should start the dev server successfully
```

The dev server will be available at `http://localhost:3000`


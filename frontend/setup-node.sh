#!/bin/bash

# Setup script to use Node.js 18 with nvm

# Load nvm
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"

# Switch to Node.js 18
echo "Switching to Node.js 18..."
nvm use 18

# Verify Node.js version
echo "Current Node.js version:"
node --version

# Verify npm version
echo "Current npm version:"
npm --version

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

echo ""
echo "Setup complete! You can now run:"
echo "  npm run dev"


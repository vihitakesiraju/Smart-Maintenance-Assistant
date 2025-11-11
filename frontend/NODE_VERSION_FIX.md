# Node.js Version Issue Fix

## Problem

The error `ERR_REQUIRE_ESM` occurs because Node.js v12.16.3 is too old. Vite requires Node.js 18+ to run properly.

## Solution

You need to upgrade Node.js to version 18 or higher. Here are several options:

### Option 1: Install Node.js 18+ using nvm (Recommended)

1. **Install nvm (Node Version Manager):**
   ```bash
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
   ```

2. **Restart your terminal or run:**
   ```bash
   source ~/.bashrc
   # or
   source ~/.zshrc
   ```

3. **Install Node.js 18:**
   ```bash
   nvm install 18
   nvm use 18
   ```

4. **Verify installation:**
   ```bash
   node --version  # Should show v18.x.x or higher
   ```

5. **Reinstall dependencies:**
   ```bash
   cd frontend
   rm -rf node_modules package-lock.json
   npm install
   ```

6. **Run the dev server:**
   ```bash
   npm run dev
   ```

### Option 2: Install Node.js directly

1. **Download Node.js 18+ from:**
   https://nodejs.org/

2. **Install the LTS version (recommended)**

3. **Verify installation:**
   ```bash
   node --version  # Should show v18.x.x or higher
   ```

4. **Reinstall dependencies:**
   ```bash
   cd frontend
   rm -rf node_modules package-lock.json
   npm install
   ```

5. **Run the dev server:**
   ```bash
   npm run dev
   ```

### Option 3: Use Homebrew (macOS)

1. **Install Node.js 18:**
   ```bash
   brew install node@18
   ```

2. **Link it:**
   ```bash
   brew link node@18
   ```

3. **Verify installation:**
   ```bash
   node --version
   ```

4. **Reinstall dependencies and run:**
   ```bash
   cd frontend
   rm -rf node_modules package-lock.json
   npm install
   npm run dev
   ```

## Why This Is Required

- **Vite 5.x** requires Node.js 18+
- **ES Modules** support is better in Node.js 18+
- **Modern tooling** requires newer Node.js versions
- **Security** - Node.js 12 is no longer supported

## Alternative: Use Create React App (Not Recommended)

If you cannot upgrade Node.js, you could use Create React App which supports older Node.js versions, but this is not recommended as it's deprecated and doesn't use Vite.

## Verification

After upgrading, verify everything works:

```bash
node --version  # Should be v18.x.x or higher
npm --version   # Should be v9.x.x or higher
cd frontend
npm install
npm run dev
```

The dev server should start successfully on `http://localhost:3000`


# Smart Maintenance Assistant - Frontend

React + TypeScript frontend for the Smart Maintenance Assistant chatbot application.

## Features

- ⚛️ **React 18** with TypeScript
- 🎨 **Modern UI** with clean, responsive design
- 🔄 **Real-time Chat** interface
- 📊 **Performance Metrics** dashboard
- 📄 **PDF Upload** functionality
- 🚀 **Vite** for fast development and building

## Prerequisites

- Node.js 18+ and npm/yarn/pnpm
- Backend API running on `http://localhost:8000`

## Installation

1. **Install dependencies:**
   ```bash
   npm install
   # or
   yarn install
   # or
   pnpm install
   ```

2. **Set up environment variables (optional):**
   Create a `.env` file in the frontend directory:
   ```
   VITE_API_BASE_URL=http://localhost:8000
   ```

## Development

Start the development server:

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

The application will be available at `http://localhost:3000`

## Building for Production

Build the application for production:

```bash
npm run build
# or
yarn build
# or
pnpm build
```

The built files will be in the `dist` directory.

## Preview Production Build

Preview the production build:

```bash
npm run preview
# or
yarn preview
# or
pnpm preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/          # React components
│   │   ├── Header.tsx      # Header component
│   │   ├── Sidebar.tsx     # Sidebar with upload and metrics
│   │   ├── Chat.tsx        # Chat interface
│   │   ├── Message.tsx     # Message component
│   │   ├── UploadArea.tsx  # File upload component
│   │   └── MetricsPanel.tsx # Metrics display
│   ├── hooks/              # Custom React hooks
│   │   ├── useChat.ts      # Chat state management
│   │   └── useMetrics.ts  # Metrics state management
│   ├── services/           # API services
│   │   └── api.ts          # API client
│   ├── types/              # TypeScript types
│   │   └── index.ts        # Type definitions
│   ├── App.tsx             # Main App component
│   ├── App.css             # App styles
│   ├── main.tsx            # Entry point
│   └── index.css           # Global styles
├── index.html              # HTML template
├── package.json            # Dependencies
├── tsconfig.json           # TypeScript config
├── vite.config.ts         # Vite configuration
└── README.md               # This file
```

## Components

### Header
Displays the application title and current status badge.

### Sidebar
Contains:
- **UploadArea**: PDF file upload functionality
- **MetricsPanel**: Real-time performance metrics display

### Chat
Main chat interface with:
- Message history
- Input field
- Send button
- Latency indicator

### Message
Individual message component displaying:
- Message content
- Sources (for assistant messages)
- Response time metadata

## Hooks

### useChat
Manages chat state:
- Messages list
- Loading state
- Conversation ID
- Send message function
- Add system message function

### useMetrics
Manages metrics state:
- Metrics data
- Loading state
- Error handling
- Auto-refresh every 30 seconds

## API Service

The `ApiService` class handles all API communication:
- `sendMessage()`: Send chat message
- `uploadFile()`: Upload PDF file
- `getMetrics()`: Fetch performance metrics

## TypeScript Types

All API responses and component props are fully typed:
- `ChatMessage`: Message structure
- `ChatResponse`: API response for chat
- `Metrics`: Performance metrics
- `UploadResponse`: File upload response

## Styling

- CSS modules for component-specific styles
- CSS variables for theming
- Responsive design with mobile support

## Development Notes

- The app uses Vite for fast HMR (Hot Module Replacement)
- TypeScript strict mode is enabled
- ESLint is configured for code quality
- The app proxies API requests to the backend during development

## Troubleshooting

### Port already in use
Change the port in `vite.config.ts`:
```typescript
server: {
  port: 3001, // Change to available port
}
```

### API connection errors
- Ensure the backend is running on `http://localhost:8000`
- Check CORS settings in the backend
- Verify `VITE_API_BASE_URL` in `.env` if using custom URL

### Build errors
- Clear `node_modules` and reinstall dependencies
- Check TypeScript version compatibility
- Ensure all types are properly defined

## License

This project is for educational and internal use.


# Data Validation UX - Frontend

**Phase 7:** Frontend UI Development  
**Framework:** React 19 + TypeScript + Vite  
**Status:** 🚧 In Development

---

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ 
- npm 9+

### Install Dependencies

```bash
npm install
```

### Run Development Server

```bash
npm run dev
```

Frontend will be available at: **http://localhost:3000**

Backend API should be running at: **http://localhost:8000**

---

## 📦 Dependencies (To Install)

Run this command to install all remaining dependencies:

```bash
npm install react-router-dom @mui/material @mui/icons-material @emotion/react @emotion/styled axios @tanstack/react-query zustand react-dropzone react-hook-form
```

---

## 📁 Project Structure

```
frontend/
├── src/
│   ├── api/              # API client configuration
│   ├── components/       # React components
│   │   ├── common/       # Shared components
│   │   ├── file/         # File upload components
│   │   ├── validation/   # Validation components
│   │   ├── defect/       # Defect analysis components
│   │   └── layout/       # Layout components
│   ├── pages/            # Page components
│   ├── hooks/            # Custom React hooks
│   ├── store/            # Zustand state management
│   ├── types/            # TypeScript type definitions
│   ├── utils/            # Utility functions
│   └── assets/           # Static assets
├── public/               # Public assets
├── index.html            # HTML template
├── vite.config.ts        # Vite configuration
└── tsconfig.json         # TypeScript configuration
```

---

## 🛠️ Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint (after installing dependencies)

---

## 🔗 API Integration

The frontend connects to the FastAPI backend via proxy configuration in `vite.config.ts`:

```typescript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
}
```

All API calls to `/api/*` are proxied to `http://localhost:8000/api/*`

---

## 🎨 UI Framework

**Material-UI (MUI) v5**
- Pre-built React components
- Responsive design system
- Theming support

---

## 📋 Next Steps

1. Install remaining dependencies (see command above)
2. Build API client (`src/api/`)
3. Create components (`src/components/`)
4. Build pages (`src/pages/`)
5. Setup routing
6. Connect to backend API

---

## 🔧 Configuration Files

- `vite.config.ts` - Vite build configuration
- `tsconfig.json` - TypeScript compiler options
- `package.json` - Dependencies and scripts

---

**Status:** Project structure created ✅  
**Next Task:** Install UI dependencies and build components

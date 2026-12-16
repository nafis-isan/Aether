# Aether Frontend

The Aether frontend is a Nuxt 4 application. For project features, backend setup,
OpenRouter model configuration, and full development instructions, see the
[repository README](../README.md).

## Development

From this directory, install dependencies and start the frontend:

```powershell
npm install
Copy-Item .env.example .env
npm run dev
```

By default, the frontend expects the backend at `http://localhost:8000`. Adjust
`NUXT_PUBLIC_API_BASE` and `NUXT_PUBLIC_WS_BASE` in `.env` if your backend uses
different addresses.

## Production build

```powershell
npm run build
npm run preview
```

# Sentinel Guard Executive Risk Dashboard

A React + TypeScript command center for the SentinelGuard banking-fraud project.

## Local development

Requires Node.js 20 or later.

    cd command-center
    npm install
    npm run dev

Open the Vite URL shown in the terminal (normally http://localhost:5173).

## Production build

    npm run build
    npm run preview

## API integration

Set \`VITE_API_BASE_URL\` to your FastAPI base URL at build time. The default is:

    https://sentinelguard-z8uj.onrender.com

The interface connects to the existing API routes:

- \`POST /auth/login\`
- \`GET /health\`
- \`GET /analytics/summary\`
- \`GET /analytics/trends\`
- \`GET /alerts\`
- \`PATCH /alerts/{id}\`
- \`GET /transactions\`
- \`GET /model/info\`

Current backend gaps are intentionally surfaced instead of being hidden:

- Manual alert creation currently runs in browser demo state because the FastAPI backend does not yet implement \`POST /alerts\`.
- Current status updates use \`PATCH /alerts/{id}\` with a \`status\` field. The UI maps to that existing contract.
- The risk timeline and demo contributor breakdown are illustrative when API trend fields do not contain the required event-level series.

## Demo behaviour

The Live Feed toggle inserts a synthetic event every 15 seconds. High-risk simulated events create an alert in the browser session. This is a demonstration only and does not write simulated transactions to the banking database.

## Data safety

Do not enter real cardholder or banking information. Demo customer names, card masks, merchants, locations and transaction data are synthetic examples.

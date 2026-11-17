# Trekly frontend

Vue 3, Vite, Bootstrap, and Bootstrap Icons provide the user interface. All account, trek, booking, report, notification, and export data comes from the Flask API.

For the complete application, follow the setup in the root README and run this command from the project root:

```bash
.venv/bin/python dev.py
```

To run only the frontend with Flask already listening on port 5000:

```bash
bun install
bun run dev
```

Use npm equivalents if Bun is unavailable. Open the URL printed by Vite. Requests to `/api` are proxied to `http://127.0.0.1:5000` in development and preview mode.

```bash
bun run test
bun run build
bun run preview
```

`src/api.js` handles JSON requests, session cookies, and CSRF tokens. `src/store.js` holds shared server data and refreshes it after mutations. `src/App.vue` selects role-appropriate pages. Components implement admin, staff, and trekker flows. `src/style.css` contains the theme and responsive rules.

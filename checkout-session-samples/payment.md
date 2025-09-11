# Payments Integration Guide (Magpie Checkout)

This guide explains how to integrate the example flow from this repo into your own frontend projects (HTML, React, Next.js, Vue, Angular) using Magpie Checkout.

## Overview

- Keep a backend that talks to Magpie using your secret key.
- Frontend requests a Checkout Session from your backend, which returns a `checkoutUrl`.
- Frontend redirects the user to `checkoutUrl` (hosted by Magpie).
- After payment, Magpie redirects back to your `success_url?session_id=...`.
- Frontend (or backend) retrieves the session to confirm the payment result.

## Architecture

- Backend: `server/node/server.js`
  - `POST /create-checkout-session` → calls Magpie and returns `{ checkoutUrl }`.
  - `GET /checkout-session?sessionId=...` → retrieves a Checkout Session by ID.
  - `GET /config` → returns display data like unit amount and currency (remove any secrets before production).
- Frontends: `client/html/*` and `client/react-cra/*` demonstrate the flow.

## Prerequisites

- Magpie account and API keys from the dashboard.
- Node 14+ for the sample Node server (other languages possible, but not included here).

## Environment variables

Create `server/node/.env` from `.env.example` and set:

- `MAGPIE_PUBLISHABLE_KEY=<your-publishable-key>`
- `MAGPIE_SECRET_KEY=<your-secret-key>`
- `MAGPIE_CHECKOUT_API_HOST=https://pay.magpie.im/api/v2/`
- `DOMAIN=<your-website-origin>` (e.g., `https://yourapp.com` or `http://localhost:4242` for static HTML)
- `STATIC_DIR=../../client/html` (if serving the HTML demo)

Notes:
- Never expose `MAGPIE_SECRET_KEY` to the browser. Do not send it from `/config` in production.

## Backend endpoints (Node/Express)

The sample backend already implements these endpoints in `server/node/server.js`:

- `POST /create-checkout-session`
  - Request body (example):
    ```json
    { "quantity": 1 }
    ```
  - Server builds and sends:
    ```json
    {
      "currency": "php",
      "payment_method_types": ["card", "gcash", "paymaya", "alipay", "wechat", "bdo", "bpi", "metrobank", "pnb", "rcbc", "unionbank", "unionpay"],
      "line_items": [
        { "name": "Picsum photo", "amount": 2500, "currency": "php", "image": "https://picsum.photos/280/320?random=1", "quantity": 1 }
      ],
      "success_url": "<DOMAIN>/success.html",
      "cancel_url": "<DOMAIN>/canceled.html"
    }
    ```
  - Response:
    ```json
    { "checkoutUrl": "https://pay.magpie.im/cs_..." }
    ```

- `GET /checkout-session?sessionId=cs_...`
  - Returns the full Checkout Session JSON, including `payment_status` and `payment_url`.

Customize on the server:
- Build `line_items` from your real cart.
- Restrict `payment_method_types` to only those you accept.
- Optionally add `customer_email`, `customer_name`, `billing_address_collection`, `metadata`, etc.
- Set `success_url` and `cancel_url` to routes within your app.

## Frontend integration

You can use the same pattern across frameworks.

### HTML / Vanilla JS

```html
<button id="pay">Pay</button>
<script>
  document.getElementById('pay').addEventListener('click', async () => {
    const res = await fetch('/create-checkout-session', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ quantity: 1 })
    });
    const { checkoutUrl } = await res.json();
    window.location.href = checkoutUrl;
  });
</script>
```

Success page confirmation:
```js
const params = new URLSearchParams(window.location.search);
const sessionId = params.get('session_id');
if (sessionId) {
  const session = await fetch('/checkout-session?sessionId=' + sessionId).then(r => r.json());
  // e.g., check session.payment_status === 'paid'
}
```

### React

```jsx
async function onCheckoutClick(quantity = 1) {
  const res = await fetch('/create-checkout-session', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ quantity })
  });
  const { checkoutUrl } = await res.json();
  window.location.href = checkoutUrl;
}
```

Success component:
```jsx
import { useEffect, useState } from 'react';

export default function Success() {
  const [session, setSession] = useState(null);
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const sessionId = params.get('session_id');
    if (!sessionId) return;
    (async () => {
      const data = await fetch('/checkout-session?sessionId=' + sessionId).then(r => r.json());
      setSession(data);
    })();
  }, []);
  return <pre>{JSON.stringify(session, null, 2)}</pre>;
}
```

### Next.js (port the endpoints into API routes)

- Create `app/api/create-checkout-session/route.ts` (or `pages/api/create-checkout-session.ts`) and move the server logic there.
- Create `app/api/checkout-session/route.ts` for retrieval.
- From the browser, call `/api/create-checkout-session` and `/api/checkout-session` instead of the root paths.

### Vue / Angular

- Use the same `fetch('/create-checkout-session', ...)` pattern in your click handlers.
- Add a success route to consume `session_id` and GET `/checkout-session`.

## Security best practices

- Never expose `MAGPIE_SECRET_KEY` to the browser. Remove it from any client-facing responses (e.g., from `/config`).
- Validate product IDs, prices, and totals on the server. Do not trust client-calculated totals for charge amounts.
- Consider using webhooks to confirm payment status server-to-server if fulfillment is critical.

## Local development

- Start the backend (Node):
  ```bash
  cd server/node && npm install && npm start
  ```
- HTML client: visit `http://localhost:4242` (if served by the Node server via `STATIC_DIR`).
- React client: `client/react-cra` sets a dev proxy to `http://0.0.0.0:4242` so browser calls hit the Node server:
  ```bash
  cd client/react-cra && npm install && npm start
  ```

If you don’t use a proxy, configure CORS or align ports.

## Deployment checklist

- Configure environment variables on your hosting platform.
- Update `DOMAIN` to your production origin.
- Restrict `payment_method_types` to your accepted methods.
- Remove secrets from `/config` responses.
- Add HTTPS and correct callback URLs (`success_url`, `cancel_url`).

## Troubleshooting

- Redirect doesn’t happen: ensure `/create-checkout-session` responds with `{ checkoutUrl }` and your frontend uses `window.location.href = checkoutUrl`.
- `session_id` missing on success page: verify your `success_url` is correctly set and Magpie is redirecting there.
- 401/403 errors: verify `MAGPIE_SECRET_KEY` and Authorization header (Basic auth with secret key as username).
- CORS issues: use a dev proxy or enable CORS on your backend.

## References

- Magpie Checkout Sessions (v2) overview and examples: [Create/Retrieve Sessions](https://gist.github.com/domdanao/f922ba3a8c5065de02ce933322852532)
- Magpie Dashboard: [API Keys](https://dashboard.magpie.im) 
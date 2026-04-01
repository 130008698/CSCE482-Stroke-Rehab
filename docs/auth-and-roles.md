# Authentication & Roles

## Overview

The application uses **Auth0** for authentication. Users log in via Auth0's hosted login page, receive a JWT token, and include it in all API requests.

## Architecture

```
User visits app
     |
     v
Auth0 Login Page (hosted by Auth0)
     |
     v
Auth0 returns:
  - Access Token (JWT, for API calls)
  - ID Token (user profile info)
     |
     +---> Frontend stores tokens in memory (via @auth0/auth0-react)
     |
     v
API Request: Authorization: Bearer <access_token>
     |
     v
Backend validates JWT:
  1. Fetch Auth0 JWKS (public keys)
  2. Verify signature (RS256)
  3. Check audience = "https://flaskconnect/"
  4. Check issuer = "https://dev-4l7mkaod4y1ms23h.us.auth0.com/"
  5. Extract roles from custom claim
```

## Three User Roles

| Role | Description | Key Permissions |
|------|-------------|-----------------|
| **Admin** | System administrator | Create/delete physicians, manage devices, manage all users |
| **Physician** | Healthcare provider | Create/manage patients, view patient data, send messages, prescribe medications |
| **Patient** | Rehabilitation patient | View own data, send messages to physician, upload VR sessions |

> **Note:** A user can have multiple roles simultaneously (e.g., both Admin and Physician). The `User` model has boolean flags: `is_admin`, `is_physician`, `is_patient`.

## Auth0 Configuration

### Key Settings

| Setting | Value |
|---------|-------|
| Tenant Domain | `dev-4l7mkaod4y1ms23h.us.auth0.com` |
| SPA Client ID | `ReG1Y8x9A3ofBK2ycXxsVsHBwOZp1EII` |
| API Audience | `https://flaskconnect/` |
| Algorithm | RS256 |
| Roles Claim | `https://yourapp.com/roles` |

### Auth0 Dashboard Settings

**Applications > Settings:**
- Allowed Callback URLs: `http://localhost:5173, https://delightful-cliff-0ab499b10.azurestaticapps.net`
- Allowed Logout URLs: Same as above
- Allowed Web Origins: Same as above

**APIs:**
- Name: FlaskConnect
- Identifier: `https://flaskconnect/`

**User Management > Roles:**
- Admin: `rol_mAwv7X5QHvtHLVIc`
- Physician: `rol_1nXzHgi7YAyGdOb4`
- Patient: `rol_usMKVOchVlHXNwU4`

### Custom Rules/Actions

Roles must be added to the access token via an Auth0 Action or Rule. The roles are injected into the JWT under the custom claim `https://yourapp.com/roles`. This is required for the backend to read user roles from the token.

## Backend Authentication (`backend/auth.py`)

### `@requires_auth` Decorator

Every protected endpoint uses this decorator:

```python
@app.route('/patients/', methods=['GET'])
@requires_auth(allowed_roles=['Physician', 'Admin'])
def get_patients():
    # Only Physicians and Admins can access this
    ...
```

**How it works:**
1. Extracts token from `Authorization: Bearer <token>` header
2. Fetches Auth0 JWKS (JSON Web Key Set) to get public keys
3. Decodes and validates the JWT (signature, audience, issuer, expiration)
4. Extracts roles from `https://yourapp.com/roles` claim
5. Checks if user has at least one of the `allowed_roles`
6. Stores roles in `g.current_user_roles` and payload in `g.token_payload`

**Empty roles list** (`allowed_roles=[]`) means any authenticated user can access the endpoint.

### Error Responses

| Code | Error | Description |
|------|-------|-------------|
| 401 | `authorization_header_missing` | No `Authorization` header |
| 401 | `invalid_header` | Header format wrong or token malformed |
| 401 | `token_expired` | JWT has expired |
| 401 | `invalid_claims` | Wrong audience or issuer |
| 401 | `unauthorized` | User doesn't have required role |

## User Login Flow (WebSocket)

The most complex auth logic happens on WebSocket connect (`backend/controllers/connection.py`):

```
User connects via WebSocket
     |
     v
@requires_auth validates JWT
     |
     v
Fetch user info from Auth0 Management API
     |
     v
Look up user by email in database
     |
     +---> User NOT in database?
     |        |
     |        +---> Has Auth0 roles? -> Create user in DB -> emit 'user_info'
     |        |
     |        +---> No roles? -> emit 'wait' (needs admin to add them)
     |
     +---> User IN database?
              |
              +---> pending=True? -> Assign roles in Auth0 -> emit 'relogin'
              |
              +---> Roles match Auth0? -> emit 'user_info'
              |
              +---> Roles mismatch? -> Sync roles to Auth0 -> emit 'relogin'
```

### The `pending` Flag

When an admin creates a patient or physician in the app, the user might not have an Auth0 account yet:

1. Admin creates patient with email `john@example.com`
2. System checks if email exists in Auth0
3. If **not found in Auth0**: `pending = True` (user hasn't signed up yet)
4. When John signs up with Auth0 and connects:
   - System sees `pending = True`
   - Assigns roles in Auth0 via Management API
   - Sets `pending = False`
   - Emits `relogin` so the new roles take effect

## Frontend Authentication

### Setup (`frontend/src/App.jsx`)

```jsx
import { Auth0Provider } from '@auth0/auth0-react';

<Auth0Provider
    domain={import.meta.env.VITE_AUTH0_DOMAIN}
    clientId={import.meta.env.VITE_AUTH0_CLIENT_ID}
    authorizationParams={{
        redirect_uri: window.location.origin,
        audience: import.meta.env.VITE_API_AUDIENCE,
    }}
>
    <App />
</Auth0Provider>
```

### Making Authenticated API Calls

```jsx
import { useAuth0 } from '@auth0/auth0-react';

const { getAccessTokenSilently } = useAuth0();

// Get token
const token = await getAccessTokenSilently();

// Use in API call
const response = await fetch(`${BACKEND_URL}/patients/`, {
    headers: {
        'Authorization': `Bearer ${token}`,
        'Accept': 'application/json'
    }
});
```

### Route Protection (`frontend/src/components/ProtectedRoute.jsx`)

Routes are protected based on authentication status. The user is redirected based on their role after login:
- Admin -> AdminView
- Physician -> PhysicianView
- Patient -> PatientView

## Troubleshooting

### "You do not have the required permissions"
- Check that the user has the correct role in Auth0 Dashboard > User Management > Users
- Verify the Auth0 Action/Rule is adding roles to the `https://yourapp.com/roles` claim

### "token is expired"
- Tokens are short-lived. The frontend should use `getAccessTokenSilently()` which auto-refreshes

### User stuck in "wait" state
- The user doesn't have any roles assigned in Auth0
- An admin needs to create them as a patient/physician in the app first

### "Please login again" keeps appearing
- The database and Auth0 roles are out of sync
- Check both the database `users` table and Auth0 Dashboard to see if roles match

# Testing Guide

## Backend Tests (pytest)

### Prerequisites

- PostgreSQL running with a test database
- `TEST_DATABASE_URL` set in `.env`
- Auth0 test user credentials set (`TEST_USER_EMAIL`, `TEST_USER_PASSWORD`)

### Running Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage report
pytest --cov --cov-report=html --cov-report=term

# Run a specific test file
pytest tests/test_patient_integration.py

# Run a specific test
pytest tests/test_patient_integration.py::test_get_patients

# Run with verbose output
pytest -v
```

### View Coverage Report

After running with `--cov-report=html`, open `backend/htmlcov/index.html` in a browser.

### Test Structure

```
backend/tests/
├── Unit Tests (test model creation and serialization)
│   ├── test_user_unit.py
│   ├── test_auth_unit.py
│   ├── test_chat_unit.py
│   ├── test_chat_message_unit.py
│   ├── test_device_unit.py
│   ├── test_medication_unit.py
│   ├── test_motion_file_unit.py
│   └── test_patient_document_unit.py
│
├── Integration Tests (test full API endpoints)
│   ├── test_patient_integration.py
│   ├── test_physician_integration.py
│   ├── test_admin_integration.py
│   ├── test_device_integration.py
│   ├── test_motion_file_integration.py
│   ├── test_motion_readings_integration.py
│   ├── test_chat_message_integration.py
│   ├── test_medication_integration.py
│   └── test_patient_document_integration.py
│
└── Pipeline Tests
    └── test_motion_file_transfer.py  (8 tests for the full Azure pipeline)
```

### Test Fixtures (`backend/conftest.py`)

The `conftest.py` file provides shared test fixtures:

**`app` fixture** (module scope):
- Creates a Flask test app using `create_app()` from `app_setup.py`
- Creates all database tables
- Drops all tables after the module completes

**`client` fixture** (module scope):
- Flask test client for making HTTP requests

**`populate_database` fixture** (function scope):
- Seeds test data before each test, cleans up after:
  - User id=1: Test Physician
  - User id=2: Test Admin
  - User id=3: Test Patient
  - Chat between patient (3) and physician (1)
  - A ChatMessage, Device (assigned to patient), Device (unassigned)
  - Medication, Motion_File, MotionReading, PatientDocument

**`access_token` fixture** (session scope):
- Gets a real Auth0 access token using the test user credentials
- Uses Auth0's `password` grant type
- The token is reused across all tests in the session

### Writing New Tests

Example integration test:

```python
def test_get_patients(client, access_token, populate_database):
    response = client.get('/patients/',
        headers={'Authorization': f'Bearer {access_token}'})

    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]['first_name'] == 'Test'
```

**Key points:**
- Always include `access_token` fixture for authenticated endpoints
- Use `populate_database` fixture to ensure test data exists
- The test database is reset between test functions (within the same module)

### App Setup for Testing (`backend/app_setup.py`)

Tests use `create_app()` instead of the main `app.py`. This factory function:
- Uses `TEST_DATABASE_URL` instead of `DATABASE_URL`
- Sets up the same blueprints and extensions
- Includes the same endpoints (`/file_upload`, `/sas_token`)
- Does **not** initialize Talisman (HTTPS enforcement)

---

## Frontend Tests (Vitest)

### Running Tests

```bash
cd frontend

# Run all tests
npm run test

# Run in watch mode (re-runs on file changes)
npm run test:watch

# Run with coverage
npm run test:coverage
```

### Test Structure

```
frontend/src/tests/
├── setup.js              # Global test setup (mocks)
├── App.test.jsx
├── Home.test.jsx
├── PatientView.test.jsx
├── PhysicianView.test.jsx
├── AdminView.test.jsx
├── AddPatient.test.jsx
├── Medications.test.jsx
└── ProtectedRoute.test.jsx
```

### Test Setup (`frontend/src/tests/setup.js`)

The setup file configures global mocks for:
- Auth0 (`@auth0/auth0-react`)
- `fetch` API
- Socket.IO
- Environment variables

### Writing New Tests

Example component test:

```jsx
import { render, screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import MyComponent from '../components/MyComponent';

describe('MyComponent', () => {
    it('renders correctly', () => {
        render(<MyComponent />);
        expect(screen.getByText('Expected Text')).toBeInTheDocument();
    });
});
```

### Test Configuration (`frontend/vitest.config.js`)

- Uses `@vitejs/plugin-react` for JSX support
- Test environment: `jsdom` (simulates browser DOM)
- Setup file: `src/tests/setup.js`

---

## CI/CD Testing

Tests run automatically on GitHub Actions:

- **Backend tests**: On push/PR to `main` with `backend/**` changes
- **Frontend tests**: On push/PR to `main` with `frontend/**` changes

Coverage reports are uploaded as artifacts and can be downloaded from the Actions tab.

See [Deployment Guide](deployment.md) for details on the CI/CD workflows.

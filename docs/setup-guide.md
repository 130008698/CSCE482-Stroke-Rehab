# Development Environment Setup Guide

## Prerequisites

Install the following before proceeding:

| Software | Version | Download |
|----------|---------|----------|
| Python | 3.10+ | https://www.python.org/downloads/ |
| Node.js | 22+ | https://nodejs.org/ |
| PostgreSQL | Latest | https://www.postgresql.org/download/ |
| Git | Latest | https://git-scm.com/ |

## Step 1: Clone the Repository

```bash
git clone https://github.com/derian-c/CSCE482-Stroke-Rehab.git
cd CSCE482-Stroke-Rehab
```

## Step 2: Set Up PostgreSQL Database

1. Start PostgreSQL service
2. Create the database:

```sql
CREATE DATABASE stroke_rehab_test;
```

3. Note down your connection string:
   - Format: `postgresql://USERNAME:PASSWORD@localhost:5432/stroke_rehab_test`
   - Example: `postgresql://postgres:mypassword@localhost:5432/stroke_rehab_test`

## Step 3: Set Up the Backend

```bash
cd backend
```

### Create virtual environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure environment variables

Create a `.env` file in the `backend/` directory:

```env
# ---- Database ----
DATABASE_URL=postgresql://postgres:PASSWORD@localhost:5432/stroke_rehab_test
TEST_DATABASE_URL=postgresql://postgres:PASSWORD@localhost:5432/stroke_rehab_test

# ---- Frontend URL (for CORS) ----
FRONTEND_URL=http://localhost:5173

# ---- Auth0 ----
AUTH0_DOMAIN=dev-4l7mkaod4y1ms23h.us.auth0.com
AUTH0_CLIENT_ID=ReG1Y8x9A3ofBK2ycXxsVsHBwOZp1EII
AUTH0_CLIENT_SECRET=<get from Auth0 dashboard>
API_AUDIENCE=https://flaskconnect/

# Auth0 Management API (for assigning roles to users)
AUTH0_MANAGEMENT_ID=XDd0okjLR5njLBI60YAcOp8nud6XS7H7
AUTH0_MANAGEMENT_SECRET=<get from Auth0 dashboard>

# Auth0 Role IDs (find in Auth0 > User Management > Roles)
AUTH0_ADMIN_ROLE_ID=rol_mAwv7X5QHvtHLVIc
AUTH0_PHYSICIAN_ROLE_ID=rol_1nXzHgi7YAyGdOb4
AUTH0_PATIENT_ROLE_ID=rol_usMKVOchVlHXNwU4

# Test user for automated testing (create in Auth0 dashboard)
TEST_USER_EMAIL=<test user email>
TEST_USER_PASSWORD=<test user password>

# ---- Azure Blob Storage ----
AZURE_STORAGE_ACCOUNT_NAME=strokerehab
AZURE_ACCESS_KEY=<get from Azure Portal>

# ---- Motion File Converter ----
# IP address of the Docker container running the converter service
CONVERTER_IP_ADDRESS=<converter container IP>

# ---- VR API Key (for Unreal Engine integration) ----
VR_API_KEY=<any secret string you choose>
```

### Environment Variable Reference

| Variable | Where to get it | Purpose |
|----------|----------------|---------|
| `DATABASE_URL` | Your PostgreSQL setup | Connect to the database |
| `TEST_DATABASE_URL` | Same as above or separate test DB | Database for running pytest |
| `FRONTEND_URL` | Usually `http://localhost:5173` | CORS allowed origin |
| `AUTH0_DOMAIN` | Auth0 Dashboard > Applications > Settings | Auth0 tenant domain |
| `AUTH0_CLIENT_ID` | Auth0 Dashboard > Applications > Settings | SPA client identifier |
| `AUTH0_CLIENT_SECRET` | Auth0 Dashboard > Applications > Settings | SPA client secret |
| `API_AUDIENCE` | Auth0 Dashboard > APIs | Token audience identifier |
| `AUTH0_MANAGEMENT_ID` | Auth0 Dashboard > APIs > Auth0 Management API > Machine to Machine | Management API client |
| `AUTH0_MANAGEMENT_SECRET` | Same as above | Management API secret |
| `AUTH0_ADMIN_ROLE_ID` | Auth0 Dashboard > User Management > Roles > Admin | Role identifier |
| `AUTH0_PHYSICIAN_ROLE_ID` | Auth0 Dashboard > User Management > Roles > Physician | Role identifier |
| `AUTH0_PATIENT_ROLE_ID` | Auth0 Dashboard > User Management > Roles > Patient | Role identifier |
| `TEST_USER_EMAIL` | Create a test user in Auth0 Dashboard > User Management | For automated tests |
| `TEST_USER_PASSWORD` | Set when creating the test user | For automated tests |
| `AZURE_STORAGE_ACCOUNT_NAME` | Azure Portal > Storage Account > Overview | Azure Blob access |
| `AZURE_ACCESS_KEY` | Azure Portal > Storage Account > Access Keys | Azure Blob access |
| `CONVERTER_IP_ADDRESS` | IP of the converter Docker container | Motion file conversion |
| `VR_API_KEY` | You define this value | API key for Unreal Engine sync |

### Run database migrations

```bash
flask db upgrade
```

This creates all the necessary tables in your PostgreSQL database.

### (Optional) Seed test data

```bash
python seed.py
```

This creates sample physicians, patients, chats, and motion files for development.

### Start the backend

```bash
python app.py
```

The server starts at **http://localhost:8000**.

## Step 4: Set Up the Frontend

Open a new terminal:

```bash
cd frontend
npm install
```

### Configure environment variables

Create a `.env` file in the `frontend/` directory:

```env
VITE_BACKEND_URL=http://localhost:8000
VITE_AUTH0_DOMAIN=dev-4l7mkaod4y1ms23h.us.auth0.com
VITE_AUTH0_CLIENT_ID=ReG1Y8x9A3ofBK2ycXxsVsHBwOZp1EII
VITE_AUTH0_SECRET=<same as AUTH0_CLIENT_SECRET>
VITE_AUTH0_ISSUER_BASE_URL=https://dev-4l7mkaod4y1ms23h.us.auth0.com
VITE_API_AUDIENCE=https://flaskconnect/
```

### Start the frontend

```bash
npm run dev
```

The app starts at **http://localhost:5173**.

## Step 5: Set Up Azure Blob Storage (Optional)

Only needed if you want motion file upload/download to work.

1. Create an Azure Storage Account (or use existing: `strokerehab`)
2. Get the access key from Azure Portal > Storage Account > Access Keys
3. Set `AZURE_STORAGE_ACCOUNT_NAME` and `AZURE_ACCESS_KEY` in backend `.env`
4. Create the blob containers:

```bash
cd backend
python setup_azure_containers.py
```

This creates two containers:
- `motion-files` - For .sto and .gltf motion files
- `patient-records` - For medical documents (PDFs, etc.)

## Step 6: Set Up the Converter Service (Optional)

Only needed if you want the `.sto` -> `.gltf` conversion pipeline to work.

```bash
docker pull enigmap2/strokerehab
docker run -p 5050:5050 enigmap2/strokerehab /bin/bash -c "cd /root/flashApp; ./start.sh"
```

Set `CONVERTER_IP_ADDRESS` in your backend `.env` to the container's IP address.

## Verification Checklist

- [ ] Backend starts without errors at http://localhost:8000
- [ ] Frontend starts at http://localhost:5173
- [ ] Auth0 login works (redirects to Auth0 login page and back)
- [ ] After login, user info displays correctly
- [ ] Database tables exist (check with `flask db current`)

## Common Issues

### "relation does not exist" error
Run `flask db upgrade` to create tables.

### Auth0 login redirects to a blank page
Check that your Auth0 callback URLs include `http://localhost:5173` in Auth0 Dashboard > Applications > Settings > Allowed Callback URLs.

### CORS errors in browser console
Ensure `FRONTEND_URL` in backend `.env` matches the frontend URL exactly (including port).

### WebSocket connection fails
Make sure both frontend and backend are running. The frontend's `VITE_BACKEND_URL` must point to the backend's actual URL.

### "pip install psycopg2 fails"
On some systems, you need PostgreSQL dev libraries:
- **Ubuntu/Debian**: `sudo apt install libpq-dev`
- **macOS**: `brew install postgresql`
- **Windows**: Use `pip install psycopg2-binary` instead

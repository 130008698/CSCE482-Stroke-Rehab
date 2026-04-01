# Deployment Guide

## Production Architecture

| Service | Platform | URL |
|---------|----------|-----|
| Backend API | Azure Web App (`StrokeBackend`) | Deployed automatically from `main` |
| Frontend | Azure Static Web App | `delightful-cliff-0ab499b10.azurestaticapps.net` |
| Database | PostgreSQL | Hosted (see backend env config) |
| File Storage | Azure Blob Storage (`strokerehab`) | `strokerehab.blob.core.windows.net` |
| Converter | Docker container | Runs on separate VM/container |

## CI/CD Pipelines (GitHub Actions)

All workflow files are in `.github/workflows/`.

### 1. Backend Tests (`backend_tests.yml`)

**Triggers:** Push or PR to `main` with changes in `backend/**`

```
Steps:
  1. Spin up PostgreSQL service container
  2. Checkout code
  3. Setup Python 3.10
  4. pip install -r requirements.txt
  5. pytest --cov --cov-report=html
  6. Upload coverage report as artifact
```

**Required GitHub Secrets:**
- `AUTH0_DOMAIN_ONLY`, `AUTH0_CLIENT_ID`, `API_AUDIENCE`
- `TEST_USER_EMAIL`, `TEST_USER_PASSWORD`
- `AUTH0_MANAGEMENT_ID`, `AUTH0_MANAGEMENT_SECRET`
- `AUTH0_ADMIN_ROLE_ID`, `AUTH0_PATIENT_ROLE_ID`, `AUTH0_PHYSICIAN_ROLE_ID`

### 2. Frontend Tests (`frontend_tests.yml`)

**Triggers:** Push or PR to `main` with changes in `frontend/**`

```
Steps:
  1. Checkout code
  2. Setup Node.js 22
  3. npm install
  4. npm run test:coverage (Vitest)
  5. Upload coverage report as artifact
```

**Required GitHub Secrets:**
- `VITE_BACKEND_URL`, `VITE_AUTH0_DOMAIN`, `VITE_AUTH0_CLIENT_ID`
- Other `VITE_*` environment variables

### 3. Backend Deploy (`main_strokebackend.yml`)

**Triggers:** Push to `main` with changes in `backend/**`

```
Build Job:
  1. Checkout code
  2. Setup Python 3.10, create venv, pip install
  3. Zip backend for deployment
  4. Upload artifact

Deploy Job:
  1. Download build artifact
  2. Login to Azure (OIDC with service principal)
  3. Deploy to Azure Web App 'StrokeBackend' (Production slot)
```

**Required GitHub Secrets:**
- `AZUREAPPSERVICE_CLIENTID_*` - Azure service principal client ID
- `AZUREAPPSERVICE_TENANTID_*` - Azure tenant ID
- `AZUREAPPSERVICE_SUBSCRIPTIONID_*` - Azure subscription ID

### 4. Frontend Deploy (`azure-static-web-apps-delightful-cliff-*.yml`)

**Triggers:** Push to `main` with changes in `frontend/**`

Deploys using the Azure Static Web Apps GitHub Action.

## Manual Deployment Steps

### Deploy Backend to Azure

If you need to deploy manually (not via CI/CD):

1. **Install Azure CLI** and login:
   ```bash
   az login
   ```

2. **Set environment variables** in Azure:

   Go to Azure Portal > App Services > StrokeBackend > Configuration > Application Settings

   Add all the same environment variables from your local `.env` file.

3. **Deploy:**
   ```bash
   cd backend
   zip -r release.zip . -x "venv/*" "__pycache__/*" ".pytest_cache/*"
   az webapp deploy --resource-group <group> --name StrokeBackend --src-path release.zip
   ```

### Deploy Frontend to Azure

The frontend is deployed as a Static Web App:

1. Build the frontend:
   ```bash
   cd frontend
   npm run build
   ```

2. The `dist/` folder is deployed automatically by the GitHub Action, or manually via:
   ```bash
   npx @azure/static-web-apps-cli deploy ./dist
   ```

### Frontend Routing Config

`frontend/staticwebapp.config.json` handles SPA routing for Azure Static Web Apps. It ensures all routes fall back to `index.html` so React Router works correctly.

## Database Migrations in Production

After deploying backend changes that include new migrations:

```bash
# SSH into the Azure Web App or run in the deployment script
flask db upgrade
```

> **Important:** Always run migrations before the new code goes live if there are schema changes.

## Azure Blob Storage Setup

### Containers

| Container | Purpose | Files |
|-----------|---------|-------|
| `motion-files` | Motion data | Input `.sto` files and converted `.gltf` files |
| `patient-records` | Medical docs | PDFs, images, and other patient documents |

### Create Containers (first time only)

```bash
cd backend
python setup_azure_containers.py
```

### SAS Token Access

The frontend accesses blobs via SAS (Shared Access Signature) tokens:
1. Frontend requests: `GET /sas_token/motion-files`
2. Backend generates a 1-hour token with read/write/delete permissions
3. Frontend appends token to blob URLs: `{blob_url}?{sas_token}`

## Adding GitHub Secrets

When setting up CI/CD for a new environment:

1. Go to GitHub repo > Settings > Secrets and variables > Actions
2. Add all required secrets (see each workflow section above)
3. For Azure deployment, you'll need to set up a service principal:
   ```bash
   az ad sp create-for-rbac --name "StrokeRehabDeploy" --role contributor \
       --scopes /subscriptions/{sub-id}/resourceGroups/{rg-name}
   ```

## Docker (Converter Service)

The motion file converter runs as a Docker container:

```bash
# Pull the image
docker pull enigmap2/strokerehab

# Run the container
docker run -p 5050:5050 enigmap2/strokerehab /bin/bash -c "cd /root/flashApp; ./start.sh"
```

Set `CONVERTER_IP_ADDRESS` in the backend `.env` to the container's IP address.

> **Note:** The converter needs to be accessible from wherever the backend is running. In production, this might be a separate Azure Container Instance or VM.

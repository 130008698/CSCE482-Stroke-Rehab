Frontend (some of these will be irrelevant Auth0 isn't used for authentication)
VITE_BACKEND_URL: The URL for the backend
VITE_AUTH0_DOMAIN: The domain of the Auth0 authentication application we used
VITE_AUTH0_CLIENT_ID: The Auth0 client ID
VITE_AUTH0_SECRET: The Auth0 secret key
VITE_AUTH0_ISSUER_BASE_URL: The base url of the token issuer (the same as the Auth0 domain + the base path for the url)
VITE_API_AUDIENCE: The audience for the token (this depends on whatever the next developers decide to put, it's typically the url of the site that the token is meant for, in this case the backend)

Backend (some of these will also be irrelevant if Auth0 or Azure isn't used)
DATABASE_URL: The url for the database, we used a postgresql database
TEST_DATABASE_URL: The url for the database used when running the tests
FRONTEND_URL: The url for the frontend
AUTH0_DOMAIN: Same as in the frontend
AUTH0_CLIENT_ID: Same as in the frontend
API_AUDIENCE: Same as in the frontend
TEST_USER_EMAIL: We created a test user in Auth0 to test the authentication, this is the user's email
TEST_USER_PASSWORD: The user's password
AUTH0_MANAGEMENT_ID: Auth0 provides a management API, this is the id for it
AUTH0_MANAGEMENT_SECRET: The secret key for the management API
AUTH0_ADMIN_ROLE_ID: Auth0 allows users to have roles and each role has an ID, this is the ID for the admin role
AUTH0_PATIENT_ROLE_ID: ID for the patient role
AUTH0_PHYSICIAN_ROLE_ID: ID for the physician role
AZURE_ACCESS_KEY: This is a key used to access the storage on Azure
CONVERTER_IP_ADDRESS: The converter is the docker container we had running that would convert the motion file to a 3D animation file, this is its IP address since it wasn't an app like the frontend and backend, so it didn't have a URL.

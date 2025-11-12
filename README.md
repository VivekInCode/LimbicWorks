# Limbic Project - Full-Stack Microservices Application

A complete minimal full-stack project with two FastAPI microservices and a React frontend dashboard.

## Architecture

- **Service 1**: Handles file uploads (.exe), extracts tokens/keys using regex, stores data in SQLite, and calls Service 2 via JWT authentication
- **Service 2**: Receives updates from Service 1 (JWT authenticated) and stores records in SQLite
- **Frontend**: React (Vite) dashboard for file uploads and data visualization

## Features

- ✅ File upload (.exe files) to Service 1
- ✅ Token extraction from file content using regex patterns
- ✅ JWT-based inter-service authentication
- ✅ SQLite persistence for both services
- ✅ Real-time data display with auto-refresh
- ✅ CORS-enabled API endpoints
- ✅ Clean, modern UI with Tailwind CSS

## Prerequisites

- Python 3.8+
- Node.js 18+
- npm or yarn

## Setup

### 1. Backend Services

#### Install Python Dependencies

```bash
pip install -r requirements.txt
```

#### Run Service 1 (Port 8000)

```bash
cd service1
python main.py
```

#### Run Service 2 (Port 8001)

In a new terminal:

```bash
cd service2
python main.py
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Usage

1. Start both backend services (Service 1 on port 8000, Service 2 on port 8001)
2. Start the frontend development server
3. Open `http://localhost:5173` in your browser
4. Upload a `.exe` file using the upload button
5. View the extracted data in both Service 1 and Service 2 panels
6. Data automatically refreshes every 5 seconds and immediately after upload

### Creating Test Files

To test the system, you can generate a test `.exe` file with embedded tokens:

```bash
python create_test_exe.py
```

This creates `test_file.exe` with various token patterns. See `TEST_FILE_GUIDE.md` for detailed information about file structure and token extraction.

## API Endpoints

### Service 1 (Port 8000)

- `POST /upload` - Upload .exe file and extract tokens
- `GET /data` - Get all scan records
- `GET /health` - Health check

### Service 2 (Port 8001)

- `POST /update` - Receive update from Service 1 (JWT authenticated)
- `GET /data` - Get all records
- `GET /health` - Health check

## JWT Authentication

- Both services share a secret key: `shared_secret_key_12345`
- Service 1 generates JWT tokens when calling Service 2
- Service 2 validates JWT tokens before accepting updates
- In production, use environment variables for the secret key

## Database Schema

### Service 1 - scans table
- `id` (INTEGER PRIMARY KEY)
- `token` (TEXT)
- `payload` (TEXT)
- `created_at` (TIMESTAMP)

### Service 2 - records table
- `id` (INTEGER PRIMARY KEY)
- `token` (TEXT)
- `payload` (TEXT)
- `created_at` (TIMESTAMP)

## Token Extraction

Service 1 uses regex patterns to extract tokens/keys from uploaded files:
- Long alphanumeric strings (32+ characters)
- Hex strings (40+ characters)
- Bearer tokens
- API keys
- Token patterns

## Project Structure

```
LimbicProject/
├── service1/
│   ├── main.py
│   └── service1.db (generated)
├── service2/
│   ├── main.py
│   └── service2.db (generated)
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
├── requirements.txt
└── README.md
```

## Development

- Frontend auto-refreshes on file changes (Vite HMR)
- Backend services use uvicorn for hot-reloading
- CORS is configured for localhost development
- Database files are created automatically on first run

## Notes

- The token extraction is simulated using regex patterns
- JWT secret should be changed in production
- SQLite databases are created in the service directories
- Both services must be running for the complete workflow


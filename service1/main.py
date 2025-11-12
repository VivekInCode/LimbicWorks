from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import re
import os
import jwt
import httpx
import random
import string
from datetime import datetime, timedelta
from typing import List, Dict
from pydantic import BaseModel

app = FastAPI(title="Service 1 - File Upload Service")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# JWT configuration
JWT_SECRET = "shared_secret_key_12345"  # In production, use environment variable
JWT_ALGORITHM = "HS256"
SERVICE2_URL = "http://localhost:8001"  # Service 2 URL

# Database setup
DB_PATH = "service1.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token TEXT NOT NULL,
            payload TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

def extract_tokens(content: bytes) -> List[str]:
    """
    Extract tokens/keys from file content using regex patterns.
    Works with both text and binary files by:
    1. First trying UTF-8 text extraction
    2. Then searching binary data directly for patterns
    """
    tokens = []
    
    # Method 1: Try UTF-8 text extraction (works for text files or embedded strings)
    try:
        text = content.decode('utf-8', errors='ignore')
        
        # Common patterns for tokens/keys (patterns with groups return only group content)
        patterns_with_groups = [
            (r'Bearer\s+([A-Za-z0-9\-._~+/]+)', True),  # Bearer tokens
            (r'api[_-]?key["\']?\s*[:=]\s*["\']?([A-Za-z0-9]{20,})', True),  # API keys
            (r'token["\']?\s*[:=]\s*["\']?([A-Za-z0-9]{20,})', True),  # Tokens
        ]
        
        # Patterns without groups return full match
        patterns_without_groups = [
            r'[A-Za-z0-9]{32,}',  # Long alphanumeric strings (API keys, tokens)
            r'[A-Fa-f0-9]{40,}',  # Hex strings (SHA hashes, etc.)
        ]
        
        # Handle patterns with groups
        for pattern, has_group in patterns_with_groups:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if has_group:
                # findall returns list of group contents (strings) when one group
                tokens.extend([m for m in matches if m])
            else:
                tokens.extend(matches)
        
        # Handle patterns without groups
        for pattern in patterns_without_groups:
            matches = re.findall(pattern, text, re.IGNORECASE)
            tokens.extend(matches)
    except Exception as e:
        print(f"UTF-8 extraction failed: {e}")
    
    # Method 2: Binary pattern search (for binary .exe files)
    # Search for alphanumeric sequences in binary data directly
    try:
        # Convert bytes to string representation for pattern matching
        # Look for sequences of printable ASCII characters
        binary_text = ''.join(chr(b) if 32 <= b < 127 else ' ' for b in content)
        
        # Find long alphanumeric sequences (potential tokens)
        binary_patterns = [
            r'[A-Za-z0-9]{32,}',  # Long alphanumeric sequences
            r'[A-Fa-f0-9]{40,}',  # Hex sequences
        ]
        
        for pattern in binary_patterns:
            matches = re.findall(pattern, binary_text, re.IGNORECASE)
            tokens.extend(matches)
    except Exception as e:
        print(f"Binary extraction failed: {e}")
    
    # Deduplicate and filter out very short matches
    unique_tokens = list(set([str(t) for t in tokens if len(str(t)) >= 20]))
    return unique_tokens[:5]  # Return up to 5 tokens

def generate_jwt() -> str:
    """Generate JWT token for authenticating with Service 2"""
    payload = {
        "service": "service1",
        "exp": datetime.utcnow() + timedelta(hours=1),
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def notify_service2(token: str, payload: str):
    """Send update to Service 2 with JWT authentication"""
    jwt_token = generate_jwt()
    headers = {"Authorization": f"Bearer {jwt_token}"}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{SERVICE2_URL}/update",
                json={"token": token, "payload": payload},
                headers=headers,
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as e:
        print(f"Error calling Service 2: {e}")
        raise HTTPException(status_code=503, detail=f"Service 2 unavailable: {str(e)}")

class ScanResponse(BaseModel):
    id: int
    token: str
    payload: str
    created_at: str

class UpdateScanRequest(BaseModel):
    token: str
    payload: str

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload .exe file and extract tokens"""
    if not file.filename.endswith('.exe'):
        raise HTTPException(status_code=400, detail="File must be a .exe file")
    
    try:
        content = await file.read()
        tokens = extract_tokens(content)
        
        if not tokens:
            tokens = ["NO_TOKENS_FOUND"]
        
        # Store in Service 1 database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        token_str = ";".join(tokens)
        payload = f"File: {file.filename}, Size: {len(content)} bytes"
        
        cursor.execute(
            "INSERT INTO scans (token, payload) VALUES (?, ?)",
            (token_str, payload)
        )
        scan_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Notify Service 2
        await notify_service2(token_str, payload)
        
        return {
            "message": "File uploaded and processed successfully",
            "scan_id": scan_id,
            "tokens_found": len(tokens),
            "tokens": tokens
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.get("/data", response_model=List[ScanResponse])
async def get_data():
    """Get all scan records from Service 1"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, token, payload, created_at FROM scans ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    
    return [
        ScanResponse(
            id=row[0],
            token=row[1],
            payload=row[2],
            created_at=row[3]
        )
        for row in rows
    ]

@app.get("/data/{scan_id}", response_model=ScanResponse)
async def get_scan(scan_id: int):
    """Get a specific scan by ID"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, token, payload, created_at FROM scans WHERE id = ?", (scan_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    return ScanResponse(
        id=row[0],
        token=row[1],
        payload=row[2],
        created_at=row[3]
    )

@app.put("/data/{scan_id}", response_model=ScanResponse)
async def update_scan(scan_id: int, request: UpdateScanRequest):
    """Update a scan record"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if scan exists
        cursor.execute("SELECT id FROM scans WHERE id = ?", (scan_id,))
        existing = cursor.fetchone()
        if not existing:
            conn.close()
            raise HTTPException(status_code=404, detail=f"Scan with id {scan_id} not found")
        
        # Update the scan
        cursor.execute(
            "UPDATE scans SET token = ?, payload = ? WHERE id = ?",
            (request.token, request.payload, scan_id)
        )
        conn.commit()
        
        # Get updated record
        cursor.execute("SELECT id, token, payload, created_at FROM scans WHERE id = ?", (scan_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=404, detail="Scan not found after update")
        
        return ScanResponse(
            id=row[0],
            token=row[1],
            payload=row[2],
            created_at=row[3]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating scan: {str(e)}")

@app.delete("/data/{scan_id}")
async def delete_scan(scan_id: int):
    """Delete a scan record"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if scan exists
    cursor.execute("SELECT id FROM scans WHERE id = ?", (scan_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Scan not found")
    
    # Delete the scan
    cursor.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
    conn.commit()
    conn.close()
    
    return {"message": "Scan deleted successfully", "id": scan_id}

@app.post("/data/create-sample")
async def create_sample_scan():
    """Create a sample scan for testing"""
    sample_tokens = [
        "sk_live_" + ''.join(random.choices(string.ascii_letters + string.digits, k=32)),
        "Bearer " + ''.join(random.choices(string.ascii_letters + string.digits, k=40)),
        ''.join(random.choices(string.hexdigits.upper(), k=64)),
    ]
    
    token_str = ";".join(sample_tokens)
    payload = f"Sample scan data - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO scans (token, payload) VALUES (?, ?)",
        (token_str, payload)
    )
    scan_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return {"message": "Sample scan created", "scan_id": scan_id}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "service1"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


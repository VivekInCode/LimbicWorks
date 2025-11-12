from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import jwt
import random
import string
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

app = FastAPI(title="Service 2 - Data Service")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# JWT configuration
JWT_SECRET = "shared_secret_key_12345"  # Must match Service 1
JWT_ALGORITHM = "HS256"

# Database setup
DB_PATH = "service2.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token TEXT NOT NULL,
            payload TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

def verify_jwt(authorization: Optional[str] = Header(None)) -> dict:
    """Verify JWT token from Service 1"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    
    try:
        # Extract token from "Bearer <token>"
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        
        # Verify it's from Service 1
        if payload.get("service") != "service1":
            raise HTTPException(status_code=403, detail="Invalid service token")
        
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

class UpdateRequest(BaseModel):
    token: str
    payload: str

class UpdateRecordRequest(BaseModel):
    token: str
    payload: str

class RecordResponse(BaseModel):
    id: int
    token: str
    payload: str
    created_at: str

@app.post("/update")
async def create_record_from_service1(request: UpdateRequest, token_data: dict = Depends(verify_jwt)):
    """Receive update from Service 1 (JWT authenticated)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO records (token, payload) VALUES (?, ?)",
        (request.token, request.payload)
    )
    record_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return {
        "message": "Record updated successfully",
        "record_id": record_id,
        "token": request.token
    }

@app.get("/data", response_model=List[RecordResponse])
async def get_data():
    """Get all records from Service 2"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, token, payload, created_at FROM records ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    
    return [
        RecordResponse(
            id=row[0],
            token=row[1],
            payload=row[2],
            created_at=row[3]
        )
        for row in rows
    ]

@app.get("/data/{record_id}", response_model=RecordResponse)
async def get_record(record_id: int):
    """Get a specific record by ID"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, token, payload, created_at FROM records WHERE id = ?", (record_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Record not found")
    
    return RecordResponse(
        id=row[0],
        token=row[1],
        payload=row[2],
        created_at=row[3]
    )

@app.put("/data/{record_id}", response_model=RecordResponse)
async def update_record(record_id: int, request: UpdateRecordRequest):
    """Update a record"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if record exists
        cursor.execute("SELECT id FROM records WHERE id = ?", (record_id,))
        existing = cursor.fetchone()
        if not existing:
            conn.close()
            raise HTTPException(status_code=404, detail=f"Record with id {record_id} not found")
        
        # Update the record
        cursor.execute(
            "UPDATE records SET token = ?, payload = ? WHERE id = ?",
            (request.token, request.payload, record_id)
        )
        conn.commit()
        
        # Get updated record
        cursor.execute("SELECT id, token, payload, created_at FROM records WHERE id = ?", (record_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=404, detail="Record not found after update")
        
        return RecordResponse(
            id=row[0],
            token=row[1],
            payload=row[2],
            created_at=row[3]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating record: {str(e)}")

@app.delete("/data/{record_id}")
async def delete_record(record_id: int):
    """Delete a record"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if record exists
    cursor.execute("SELECT id FROM records WHERE id = ?", (record_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Record not found")
    
    # Delete the record
    cursor.execute("DELETE FROM records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
    
    return {"message": "Record deleted successfully", "id": record_id}

@app.post("/data/create-sample")
async def create_sample_record():
    """Create a sample record for testing"""
    sample_tokens = [
        "record_token_" + ''.join(random.choices(string.ascii_letters + string.digits, k=28)),
        "api_key_record_" + ''.join(random.choices(string.ascii_letters + string.digits, k=24)),
    ]
    
    token_str = ";".join(sample_tokens)
    payload = f"Sample record data - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO records (token, payload) VALUES (?, ?)",
        (token_str, payload)
    )
    record_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return {"message": "Sample record created", "record_id": record_id}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "service2"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)


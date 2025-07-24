from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel
import secrets

app = FastAPI()

# Simple Database
applications_db = {} # name: api_key

# Data Validation
class RegisterResponse(BaseModel):
    name: str
    api_key: str

class AppNameResponse(BaseModel):
    name: str

# ----------\ PUBLIC /----------

@app.get("/api/v1/public/register/{name}", response_model=RegisterResponse)
def register_application(name: str):
    if name in applications_db:
        raise HTTPException(status_code=400, detail="Application name already registered")
    
    api_key = secrets.token_hex(16) # generate random API Key 
    applications_db[name] = api_key
    return {"name": name, "api_key": api_key}

@app.get("/api/v1/public/applications", response_model=list[AppNameResponse])
def list_applications():
    return [{"name": name} for name in applications_db.keys()]

# ----------\ AUTHENTICATED /----------

def get_current_app(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization format")
    
    token = authorization.split(" ")[1]
    for name, key in applications_db.items():
        if key == token:
            return name

    raise HTTPException(status_code=401, detail="Invalid API key")

@app.get("/api/v1/whoami", response_model=AppNameResponse)
def whoami(current_app: str = Depends(get_current_app)):
    return {"name": current_app}
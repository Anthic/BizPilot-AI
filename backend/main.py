import sys
import os

import helpers.date_helper
import helpers.file_helper
import helpers.string_helper
import helpers.validation_helper

sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import auth, connectors, agents, dashboard

app = FastAPI (
    title="BizPilot AI API",
    version="0.1.0",
    description="Business Operating System for Bangladeshi SMEs"
)


#CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# routers

app.include_router(auth.router , prefix="/auth", tags=["Auth"])
app.include_router(connectors.router , prefix="/connectors", tags=["Connectors"])
app.include_router(agents.router , prefix="/agents", tags=["Agents"])
app.include_router(dashboard.router , prefix="/dashboard", tags=["Dashboard"])

#health check
@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "service": "BizPilot AI Backend", "version": "0.1.0"}
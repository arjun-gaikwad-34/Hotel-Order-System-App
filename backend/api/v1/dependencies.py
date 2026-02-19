from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException

# Centralized exception handling middleware
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )

async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"},
    )

# Placeholder for API dependencies
# This file will define shared dependencies for the API.
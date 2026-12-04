import logging
import json
from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from app.config import engine
from app.routes import router

app = FastAPI(title="SQLi DBMS", version="0.1.0")
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    # Invalid Unicode can itself appear in Pydantic's rejected input. Escape it
    # before encoding the response so a validation error cannot become a 500.
    return Response(
        status_code=422,
        content=json.dumps({"detail": jsonable_encoder(exc.errors())}, ensure_ascii=True),
        media_type="application/json",
    )


@app.exception_handler(IntegrityError)
async def invalid_transition(request: Request, exc: IntegrityError):
    return JSONResponse(status_code=409, content={"detail": "Operation conflicts with database constraints"})


@app.exception_handler(SQLAlchemyError)
@app.exception_handler(RuntimeError)
async def database_error(request: Request, exc: Exception):
    logging.getLogger("sqli").error("Operation failed: %s", type(exc).__name__)
    return JSONResponse(status_code=503, content={"detail": "Service temporarily unavailable"})


@app.get("/health")
def health():
    with engine().connect() as conn:
        conn.execute(text("select 1"))
    return {"status": "ready"}

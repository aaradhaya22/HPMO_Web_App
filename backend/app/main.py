"""FastAPI application entrypoint for the HPMO platform."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router as api_router
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.services.llm_service import (
    LLMResponseParseError,
    LLMTimeoutError,
    LLMUnavailableError,
)
from app.services.vector_store_service import KnowledgeBaseUnavailableError, get_vector_store_service

settings = get_settings()
configure_logging(settings.log_level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize logging and verify knowledge-base connectivity on startup."""
    logger.info(
        "Starting HPMO backend",
        extra={
            "extra_fields": {
                "collection": settings.chroma_collection_name,
                "llm_provider": settings.llm_provider,
                "llm_model": settings.llm_model,
            }
        },
    )
    try:
        count = get_vector_store_service().get_indexed_count()
        logger.info("Knowledge base verified", extra={"extra_fields": {"records": count}})
    except KnowledgeBaseUnavailableError as exc:
        logger.warning(
            "Startup knowledge base check failed; running in degraded mode",
            extra={"extra_fields": {"error": str(exc)}},
        )
    yield
    logger.info("Shutting down HPMO backend")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Enterprise HPC Memory Optimization platform combining structured RAG retrieval "
            "over historical Slurm workloads in ChromaDB with LLM-based memory reasoning."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(KnowledgeBaseUnavailableError)
    async def handle_kb_unavailable(_request: Request, exc: KnowledgeBaseUnavailableError):
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "error": "knowledge_base_unavailable",
                "detail": str(exc),
            },
        )

    @app.exception_handler(LLMUnavailableError)
    async def handle_llm_unavailable(_request: Request, exc: LLMUnavailableError):
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "error": "llm_unavailable",
                "detail": str(exc),
            },
        )

    @app.exception_handler(LLMTimeoutError)
    async def handle_llm_timeout(_request: Request, exc: LLMTimeoutError):
        return JSONResponse(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            content={
                "error": "llm_timeout",
                "detail": str(exc),
            },
        )

    @app.exception_handler(LLMResponseParseError)
    async def handle_llm_parse_error(_request: Request, exc: LLMResponseParseError):
        return JSONResponse(
            status_code=status.HTTP_502_BAD_GATEWAY,
            content={
                "error": "llm_invalid_response",
                "detail": str(exc),
            },
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "validation_error",
                "detail": exc.errors(),
            },
        )

    @app.exception_handler(ValueError)
    async def handle_value_error(_request: Request, exc: ValueError):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "invalid_request",
                "detail": str(exc),
            },
        )

    app.include_router(api_router)

    @app.get("/", include_in_schema=False)
    def root():
        return {
            "service": settings.app_name,
            "version": settings.app_version,
            "docs": "/docs",
            "health": "/api/health",
        }

    return app


app = create_app()

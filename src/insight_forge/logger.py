import logging
import structlog
import sys
from insight_forge.config import settings

def configure_logger():
    """Configure structlog based on the environment."""
    
    # If in local/dev, use a colorful console renderer.
    # If in production, output pure JSON for centralized logging platforms (ELK, Datadog).
    renderer = structlog.dev.ConsoleRenderer(colors=True) if settings.app_env != "prod" else structlog.processors.JSONRenderer()
    
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.add_log_level,
            structlog.stdlib.add_logger_name,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            # If the dict contains a "thread_id", it will be included in the JSON automatically
            renderer,
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Configure standard logging to pass through structlog
    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=logging.INFO)

# Run configuration on import
configure_logger()

def get_logger(name: str):
    return structlog.get_logger(name)

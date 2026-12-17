from logger_extra.extras.gunicorn import (
    GunicornAccessLogFilter,
    JsonErrorFormatter,
    JsonFormatter,
)

logconfig_dict = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "context": {
            "()": "logger_extra.filter.LoggerContextFilter",
        },
        "health_checks": {
            "()": GunicornAccessLogFilter,
            "ignored_paths": ["/healthz", "/readiness"],
            "match_trailing_slash": True,
        },
    },
    "formatters": {
        "json_access": {
            "()": JsonFormatter,
        },
        "json_error": {
            "()": JsonErrorFormatter,
        },
        "json_app": {
            "()": "logger_extra.formatter.JSONFormatter",
        },
    },
    "handlers": {
        "access_console": {
            "class": "logging.StreamHandler",
            "formatter": "json_access",
            "stream": "ext://sys.stdout",
        },
        "app_console": {
            "class": "logging.StreamHandler",
            "formatter": "json_app",
            "filters": ["context"],
            "stream": "ext://sys.stdout",
        },
        "error_console": {
            "class": "logging.StreamHandler",
            "formatter": "json_error",
            "filters": ["context"],
            "stream": "ext://sys.stderr",
        },
    },
    "root": {
        "handlers": ["app_console"],
        "level": "INFO",
    },
    "loggers": {
        "gunicorn.access": {
            "level": "INFO",
            "handlers": ["access_console"],
            "filters": ["health_checks"],
            "propagate": False,
        },
        "gunicorn.error": {
            "level": "INFO",
            "handlers": ["error_console"],
            "propagate": False,
        },
    },
}

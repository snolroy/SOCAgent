import os
import socket
from pathlib import Path

from dotenv import load_dotenv


load_dotenv(dotenv_path=Path(__file__).parent / ".env")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("LANGRAPH_SOC_MODEL", "gpt-4o-mini")
TEMPERATURE = 0


def validate_config() -> list[str]:
    issues: list[str] = []

    if not OPENAI_API_KEY:
        issues.append(
            "Missing OPENAI_API_KEY. Add it to the local .env file in this project."
        )

    if not OPENAI_MODEL:
        issues.append(
            "Missing LANGRAPH_SOC_MODEL. Set it in the local .env file or keep the default."
        )

    return issues


def check_network() -> str | None:
    try:
        socket.getaddrinfo("api.openai.com", 443, proto=socket.IPPROTO_TCP)
    except OSError:
        return (
            "Network check failed for api.openai.com. Verify your internet connection or run "
            "the app outside a restricted sandbox."
        )

    return None

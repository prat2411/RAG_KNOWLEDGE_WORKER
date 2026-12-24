import logging
import os
import time

from groq import APIError, AuthenticationError, Groq, RateLimitError

from shared.config import ANSWER_MODEL

MAX_TRIES = 4
MAX_WAIT = 20
BUSY_MESSAGE = "The AI service is busy right now. Please try again in a minute."

waited = {"seconds": 0.0}


class LLMError(Exception):
    pass


def wait_time(error: RateLimitError, attempt: int) -> float:
    try:
        return float(error.response.headers["retry-after"])
    except (KeyError, ValueError):
        return 2**attempt


def ask_llm(messages: list[dict], model: str = ANSWER_MODEL, api_key: str | None = None) -> str:
    api_key = api_key or os.getenv("GROQ_API_KEY")
    if not api_key:
        raise LLMError("No Groq API key found. Add GROQ_API_KEY to .env or paste a key in the sidebar.")
    client = Groq(api_key=api_key, max_retries=0, timeout=60)

    for attempt in range(MAX_TRIES):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0,
                reasoning_effort="low",
            )
            return response.choices[0].message.content or ""
        except RateLimitError as error:
            seconds = wait_time(error, attempt)
            if attempt == MAX_TRIES - 1 or seconds > MAX_WAIT:
                raise LLMError(BUSY_MESSAGE) from error
            logging.warning("Rate limited, waiting %.0f seconds", seconds)
            time.sleep(seconds)
            waited["seconds"] += seconds
        except AuthenticationError as error:
            raise LLMError("Groq did not accept this API key.") from error
        except APIError as error:
            logging.error("Groq error: %s", error)
            raise LLMError("The AI service had a problem. Please try again.") from error

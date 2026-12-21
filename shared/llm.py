"""Talks to Groq and handles the limits of its free tier."""

import logging
import os
import time

from groq import APIError, AuthenticationError, Groq, RateLimitError

from shared.config import ANSWER_MODEL

MAX_TRIES = 4
MAX_WAIT = 20  # seconds. If Groq asks for a longer wait, tell the user instead.
BUSY_MESSAGE = "The AI service is busy right now. Please try again in a minute."

# Total time spent waiting for the rate limit. The evaluation subtracts it,
# so that it measures the app's speed and not the free-tier limit.
waited = {"seconds": 0.0}


class LLMError(Exception):
    """An error with a message that is safe and clear enough to show to the user."""


def wait_time(error: RateLimitError, attempt: int) -> float:
    """Use the wait Groq asks for, or back off: 1, 2, 4... seconds."""
    try:
        return float(error.response.headers["retry-after"])
    except (KeyError, ValueError):
        return 2**attempt


def ask_llm(messages: list[dict], model: str = ANSWER_MODEL, api_key: str | None = None) -> str:
    """Send messages to Groq and return the reply, retrying when we are rate limited."""
    api_key = api_key or os.getenv("GROQ_API_KEY")
    if not api_key:
        raise LLMError("No Groq API key found. Add GROQ_API_KEY to .env or paste a key in the sidebar.")
    # max_retries=0: the library has its own hidden retries. We do it here so it is visible.
    client = Groq(api_key=api_key, max_retries=0, timeout=60)

    for attempt in range(MAX_TRIES):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0,  # no randomness: the same question gives nearly the same answer
                reasoning_effort="low",  # finding facts in a text needs little thinking
            )
            return response.choices[0].message.content or ""
        except RateLimitError as error:  # HTTP 429
            seconds = wait_time(error, attempt)
            if attempt == MAX_TRIES - 1 or seconds > MAX_WAIT:
                raise LLMError(BUSY_MESSAGE) from error
            logging.warning("Rate limited, waiting %.0f seconds", seconds)
            time.sleep(seconds)
            waited["seconds"] += seconds
        except AuthenticationError as error:
            raise LLMError("Groq did not accept this API key.") from error
        except APIError as error:
            # Log the details for us, show a simple message to the user.
            logging.error("Groq error: %s", error)
            raise LLMError("The AI service had a problem. Please try again.") from error

# API communication.
import requests
import logging
import backoff

logger = logging.getLogger(__name__)


class StripeClient:

    BASE_URL = "https://api.stripe.com/v1"

    def __init__(self, api_key):
        self.session = requests.Session()
        self.session.auth = (api_key, "")
        self.session.headers.update({
            "Accept": "application/json"
        })

    @backoff.on_exception(
        backoff.expo,
        (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout,
            requests.exceptions.HTTPError
        ),
        max_tries=5,
        jitter=backoff.full_jitter,
        giveup=lambda exc: (
            isinstance(exc, requests.exceptions.HTTPError)
            and exc.response is not None
            and exc.response.status_code < 500
            and exc.response.status_code != 429
        )
    )
    def get(self, endpoint, params=None):

        response = self.session.get(
            f"{self.BASE_URL}/{endpoint}",
            params=params,
            timeout=30
        )

        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            logger.warning(
                "Rate limited. Retry-After: %s",
                retry_after
            )

            # backoff handles retry timing; this is a
            # simplified example, not full Retry-After handling.
            response.raise_for_status()

        response.raise_for_status()

        return response.json()
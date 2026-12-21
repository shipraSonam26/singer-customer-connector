# Main execution and Singer messages.

import json
import logging
import sys
import datetime
from datetime import datetime, timezone
import singer

from tap_stripe.client import StripeClient
from tap_stripe.streams import get_customers
from tap_stripe.schemas import CUSTOMER_SCHEMA
from tap_stripe.state import StateManager


logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)

def iso_to_unix(timestamp):
    dt = datetime.fromisoformat(
        timestamp.replace("Z", "+00:00")
    )

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    return int(dt.timestamp())

def run(config, state_manager):

    client = StripeClient(config["api_key"])

    stream = "customers"

    bookmark = state_manager.get_bookmark(stream)

    if bookmark is None:
        bookmark = iso_to_unix(config["start_date"])

    page_size = config.get("page_size", 100)

    singer.write_schema(
        stream,
        CUSTOMER_SCHEMA,
        ["id"]
    )

    record_count = 0

    for customer in get_customers(
        client,
        start_timestamp=bookmark,
        page_size=page_size
    ):

        singer.write_record(stream, customer)

        state_manager.update_bookmark(
            stream,
            customer["created"]
        )

        record_count += 1

    singer.write_state(state_manager.get_state())

    # Local practice runner only.
    # A real Singer Target should persist state
    # after records are durably written.
    state_manager.save_state()

    logger.info(
        "Extraction completed. Records=%d",
        record_count
    )


def main():

    with open("config.json") as file:
        config = json.load(file)

    state_manager = StateManager("state.json")

    run(config, state_manager)


if __name__ == "__main__":
    main()

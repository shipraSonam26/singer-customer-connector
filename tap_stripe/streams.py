# Pagination and record extraction.


import logging

logger = logging.getLogger(__name__)


from datetime import datetime

def iso_to_unix(timestamp):
    dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    return int(dt.timestamp())


def get_customers(client, start_timestamp=None, page_size=100):

    params = {"limit": page_size}

    if start_timestamp is not None:
        params["created[gte]"] = start_timestamp

    while True:

        response = client.get("customers", params=params)

        customers = response.get("data", [])

        if not customers:
            break

        for customer in customers:
            yield customer

        if not response.get("has_more"):
            break

        params["starting_after"] = customers[-1]["id"]
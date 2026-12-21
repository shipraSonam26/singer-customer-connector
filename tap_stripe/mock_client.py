
class MockStripeClient:

    def __init__(self):

        self.customers = [
            {
                "id": "cus_101",
                "name": "John",
                "email": "john@example.com",
                "created": 1735689600,
                "balance": 100,
                "delinquent": False,
                "metadata": {}
            },
            {
                "id": "cus_102",
                "name": "David",
                "email": "david@example.com",
                "created": 1735776000,
                "balance": 200,
                "delinquent": False,
                "metadata": {}
            },
            {
                "id": "cus_103",
                "name": "Sarah",
                "email": "sarah@example.com",
                "created": 1735862400,
                "balance": 300,
                "delinquent": True,
                "metadata": {}
            }
        ]

    def get(self, endpoint, params=None):

        params = params or {}

        customers = self.customers

        # Simulate Stripe created[gte] filter
        timestamp = params.get("created[gte]")

        if timestamp is not None:
            customers = [
                c for c in customers
                if c["created"] >= int(timestamp)
            ]

        # Simulate Stripe cursor pagination
        cursor = params.get("starting_after")

        if cursor:
            ids = [c["id"] for c in customers]
            position = ids.index(cursor)
            customers = customers[position + 1:]

        limit = int(params.get("limit", 100))

        page = customers[:limit]

        return {
            "object": "list",
            "data": page,
            "has_more": len(customers) > limit
        }

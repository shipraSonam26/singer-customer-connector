# Automated testing.

from unittest.mock import Mock


def test_customer_pagination():

    page1 = {
        "data": [
            {"id": "cus_1", "created": 100},
            {"id": "cus_2", "created": 200}
        ],
        "has_more": True
    }

    page2 = {
        "data": [
            {"id": "cus_3", "created": 300}
        ],
        "has_more": False
    }

    client = Mock()

    client.get.side_effect = [
        page1,
        page2
    ]

    from tap_stripe.streams import get_customers

    result = list(get_customers(client))

    assert len(result) == 3

    assert result[-1]["id"] == "cus_3"

    assert client.get.call_count == 2
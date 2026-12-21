# Schema definitions.

CUSTOMER_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "name": {
            "type": ["string", "null"]
        },
        "email": {
            "type": ["string", "null"]
        },
        "created": {"type": "integer"},
        "balance": {"type": "integer"},
        "delinquent": {"type": "boolean"},
        "metadata": {
            "type": ["object", "null"],
            "additionalProperties": {
                "type": "string"
            }
        }
    }
}
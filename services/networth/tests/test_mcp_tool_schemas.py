from app.mcp.http_server import mcp


def _operation_schema(tool_name: str) -> dict:
    schema = mcp._tool_manager._tools[tool_name].parameters
    operation = schema["properties"]["operations"]["items"]
    if "$ref" in operation:
        definition_name = operation["$ref"].split("/")[-1]
        return schema["$defs"][definition_name]
    return operation


def _resolve(schema: dict, root: dict) -> dict:
    while "$ref" in schema:
        schema = root["$defs"][schema["$ref"].split("/")[-1]]
    return schema


def _array_item_schema(field: dict, root: dict) -> dict:
    array_schema = field["anyOf"][0] if "anyOf" in field else field
    return _resolve(array_schema["items"], root)


def test_cashflow_mutation_schema_exposes_payments_and_category_items():
    operation = _operation_schema("mutate_cashflows")
    fields = operation["properties"]

    assert "payments" in fields
    assert "items" in fields
    root = mcp._tool_manager._tools["mutate_cashflows"].parameters
    payment_schema = _array_item_schema(fields["payments"], root)
    item_schema = _array_item_schema(fields["items"], root)
    assert "account_name" in payment_schema["properties"]
    assert "account_id" in payment_schema["properties"]
    assert "amount" in payment_schema["properties"]
    assert "category_id" in item_schema["properties"]


def test_bank_transaction_mutation_schema_exposes_standalone_transaction_fields():
    operation = _operation_schema("mutate_bank_transactions")
    fields = operation["properties"]

    assert {"action", "account_id", "account_name", "date", "description", "amount", "cashflow_id"} <= set(fields)
    assert "standalone" in fields["cashflow_id"]["description"].lower()

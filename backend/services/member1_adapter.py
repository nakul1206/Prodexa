import json
from typing import Any, Dict, Union
from pydantic import ValidationError

from schemas.product import Product


class Member1ValidationError(Exception):
    """Custom exception raised when Member 1 AI output fails contract validation."""

    def __init__(self, message: str, errors: list = None):
        super().__init__(message)
        self.message = message
        self.errors = errors or []


def validate_member1_output(raw_data: Union[Dict[str, Any], str]) -> Product:
    """
    Validate raw structured data received from Member 1 against the canonical ProductIQ contract.

    Accepts:
        raw_data: Dict or JSON string representing extracted product data.

    Returns:
        Product: Validated Pydantic Product model.

    Raises:
        Member1ValidationError: If data fails contract schema validation.
    """
    try:
        if isinstance(raw_data, str):
            raw_dict = json.loads(raw_data)
        elif isinstance(raw_data, dict):
            raw_dict = raw_data
        else:
            raise Member1ValidationError(
                f"Expected dictionary or JSON string from Member 1, received {type(raw_data).__name__}"
            )

        return Product.model_validate(raw_dict)
    except json.JSONDecodeError as e:
        raise Member1ValidationError(f"Invalid JSON string from Member 1: {str(e)}") from e
    except ValidationError as e:
        formatted_errors = []
        for err in e.errors():
            loc = " -> ".join(str(item) for item in err.get("loc", []))
            msg = err.get("msg", "")
            formatted_errors.append(f"Field '{loc}': {msg}")

        summary_msg = "Member 1 data failed ProductIQ contract validation:\n" + "\n".join(formatted_errors)
        raise Member1ValidationError(summary_msg, errors=e.errors()) from e

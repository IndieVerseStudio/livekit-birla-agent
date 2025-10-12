from typing import Dict, Any
from livekit.agents import function_tool, RunContext
from utils.common import (
    create_error_response, create_success_response, validate_required_fields,
    normalize_phone_number, is_valid_indian_phone, format_phone_number
)
from utils.base_tool import BaseTool


class PhoneVerificationTool(BaseTool):
    def __init__(self):
        super().__init__("Phone Verification Tool")
    
    def process(self, phone: str) -> Dict[str, Any]:
        error = validate_required_fields({"phone": phone}, ["phone"])
        if error:
            return create_error_response(error)
        
        clean_phone = normalize_phone_number(phone)
        
        if not is_valid_indian_phone(clean_phone):
            return create_error_response(
                "Invalid phone number",
                phone=phone,
                is_valid=False,
                error_details=self._get_validation_error(clean_phone)
            )
        
        return create_success_response(
            phone=phone,
            is_valid=True,
            country_code="+91",
            formatted_phone=format_phone_number(clean_phone),
            message="Valid Indian phone number"
        )
    
    def _get_validation_error(self, clean_phone: str) -> str:
        if len(clean_phone) != 10:
            return "Phone number must be 10 digits"
        if clean_phone.startswith('0'):
            return "Phone number cannot start with 0"
        if clean_phone.startswith('1'):
            return "Phone number cannot start with 1"
        if not clean_phone.isdigit():
            return "Phone number must contain only digits"
        return "Invalid phone number format"


def verify_phone_number_func(phone: str) -> Dict[str, Any]:
    tool = PhoneVerificationTool()
    return tool.execute(phone=phone)


@function_tool()
async def verify_phone_number(context: RunContext, phone: str) -> dict:
    """
    Verifies the validity of a phone number.
    """
    return verify_phone_number_func(phone=phone)
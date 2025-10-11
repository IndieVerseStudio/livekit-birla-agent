from typing import Dict, Any, List
from livekit.agents import function_tool, RunContext
from utils.common import (
    read_csv_file, filter_rows_by_field, find_row_by_field,
    create_error_response, create_success_response, validate_required_fields,
    normalize_phone_number, clean_string
)
from utils.base_tool import CSVTool


class CustomerLookupTool(CSVTool):
    def __init__(self):
        super().__init__("Customer Lookup Tool")
    
    def process(self, mobile_number: str = None, opus_id: str = None) -> Dict[str, Any]:
        if mobile_number:
            return self._lookup_by_phone(mobile_number)
        elif opus_id:
            return self._lookup_by_opus_id(opus_id)
        else:
            return create_error_response("Either mobile_number or opus_id is required")
    
    def _lookup_by_phone(self, mobile_number: str) -> Dict[str, Any]:
        error = validate_required_fields({"mobile_number": mobile_number}, ["mobile_number"])
        if error:
            return create_error_response(error)
        
        clean_phone = normalize_phone_number(mobile_number)
        if len(clean_phone) != 10:
            return create_error_response(f"Invalid mobile number format. Please provide a 10-digit mobile number. You provided: {mobile_number}")
        
        csv_result = self.read_csv_data("data/mock.csv")
        if not csv_result["success"]:
            return create_error_response("Customer data file not found")
        
        rows = filter_rows_by_field(csv_result["data"], "mobile_number", clean_phone)
        if not rows:
            return create_error_response(f"No customer found with mobile number: {mobile_number}")
        
        customer = self._format_customer_data(rows[0])
        return create_success_response(phone=mobile_number, customer=customer)
    
    def _lookup_by_opus_id(self, opus_id: str) -> Dict[str, Any]:
        error = validate_required_fields({"opus_id": opus_id}, ["opus_id"])
        if error:
            return create_error_response(error)
        
        csv_result = self.read_csv_data("data/mock.csv")
        if not csv_result["success"]:
            return create_error_response("Customer data file not found")
        
        customer_row = find_row_by_field(csv_result["data"], "opus_id", opus_id.strip())
        if not customer_row:
            return create_error_response(f"No customer found with Opus ID: {opus_id}")
        
        customer = self._format_customer_data(customer_row)
        return create_success_response(opus_pc_id=opus_id, customer=customer)
    
    def _format_customer_data(self, row: Dict[str, str]) -> Dict[str, str]:
        return {
            "id": row.get("id", ""),
            "name": clean_string(f"{row.get('first_name', '')} {row.get('last_name', '')}"),
            "phone": row.get("mobile_number", ""),
            "email": row.get("email", ""),
            "opus_pc_id": row.get("opus_id", ""),
            "kyc_status": row.get("kyc_status", ""),
            "account_status": row.get("status", ""),
        }


def get_customer_lookup(mobile_number: str) -> Dict[str, Any]:
    tool = CustomerLookupTool()
    return tool.execute(mobile_number=mobile_number)


def get_customer_lookup_by_opus_id(opus_id: str) -> Dict[str, Any]:
    tool = CustomerLookupTool()
    return tool.execute(opus_id=opus_id)


@function_tool()
async def customer_lookup_tool(context: RunContext, mobile_number: str) -> str:
    """Looks up customer details using their mobile number."""
    result = get_customer_lookup(mobile_number)
    if result["success"]:
        customer = result["customer"]
        return f"Found {len([customer])} account(s): {customer}. Multiple accounts: False."
    else:
        return f"PHONE_LOOKUP_FAILED: {result['error']}. Please ask customer for their Opus ID for verification."


@function_tool()
async def customer_lookup_by_opus_id_tool(context: RunContext, opus_id: str) -> str:
    """Looks up customer details using their Opus ID."""
    result = get_customer_lookup_by_opus_id(opus_id)
    if result["success"]:
        customer = result["customer"]
        return f"Found account: {customer}."
    else:
        return f"No account found for Opus ID {opus_id}."
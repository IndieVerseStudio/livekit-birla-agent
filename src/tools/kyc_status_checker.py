from typing import Dict, Any
from livekit.agents import function_tool, RunContext
from utils.common import (
    read_csv_file, find_row_by_field, create_error_response, create_success_response,
    validate_required_fields, clean_string
)
from utils.base_tool import CSVTool


class KYCStatusCheckerTool(CSVTool):
    def __init__(self):
        super().__init__("KYC Status Checker Tool")
    
    def process(self, opus_pc_id: str) -> Dict[str, Any]:
        error = validate_required_fields({"opus_pc_id": opus_pc_id}, ["opus_pc_id"])
        if error:
            return create_error_response(error)
        
        csv_result = self.read_csv_data("data/mock.csv")
        if not csv_result["success"]:
            return create_error_response("Customer data file not found")
        
        customer_row = find_row_by_field(csv_result["data"], "opus_id", opus_pc_id.strip())
        if not customer_row:
            return create_error_response("Customer not found", opus_pc_id=opus_pc_id)
        
        kyc_status = clean_string(customer_row.get("kyc_status", ""))
        account_status = clean_string(customer_row.get("status", ""))
        days_since_kyc = int(customer_row.get("data_created", 0))
        is_approved = kyc_status.upper() == "APPROVED"
        
        message = self._get_kyc_message(kyc_status, account_status, days_since_kyc)
        
        customer = {
            "id": customer_row.get("id", ""),
            "name": clean_string(f"{customer_row.get('first_name', '')} {customer_row.get('last_name', '')}"),
            "phone": customer_row.get("mobile_number", ""),
            "email": customer_row.get("email", ""),
            "opus_pc_id": customer_row.get("opus_id", ""),
            "kyc_status": kyc_status,
            "account_status": account_status,
            "days_since_kyc_completion": days_since_kyc,
        }
        
        return create_success_response(
            opus_pc_id=opus_pc_id,
            kyc_status=kyc_status,
            account_status=account_status,
            days_since_kyc_completion=days_since_kyc,
            is_kyc_approved=is_approved,
            message=message,
            customer=customer
        )
    
    def _get_kyc_message(self, kyc_status: str, account_status: str, days_since_kyc: int) -> str:
        status_upper = kyc_status.upper()
        if status_upper == "F":
            if days_since_kyc >= 30:
                return f"Full KYC completed {days_since_kyc} days ago (beyond 30-day timeline)"
            else:
                remaining_days = 30 - days_since_kyc
                return f"Full KYC completed {days_since_kyc} days ago (within 30-day timeline, {remaining_days} days remaining)"
        elif status_upper == "P":
            return f"Partial KYC - Aadhar/PAN pending, completed {days_since_kyc} days ago"
        elif status_upper == "N":
            return f"No KYC - Not started yet"
        elif status_upper == "APPROVED":
            return f"KYC is approved and account is {account_status.lower()}"
        elif status_upper == "PENDING":
            return f"KYC is pending approval"
        elif status_upper == "REJECTED":
            return f"KYC is rejected and account is {account_status.lower()}"
        else:
            return f"KYC status is {kyc_status.lower()}"


def get_kyc_status(opus_pc_id: str) -> Dict[str, Any]:
    tool = KYCStatusCheckerTool()
    return tool.execute(opus_pc_id=opus_pc_id)


def kyc_status_checker_func(opus_pc_id: str) -> Dict[str, Any]:
    return get_kyc_status(opus_pc_id)


@function_tool()
async def kyc_status_checker_tool(context: RunContext, opus_pc_id: str) -> dict:
    """Checks the KYC status of a customer using their Opus ID."""
    return kyc_status_checker_func(opus_pc_id=opus_pc_id)
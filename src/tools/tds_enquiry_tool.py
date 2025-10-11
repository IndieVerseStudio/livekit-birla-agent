from typing import Any, Dict, List
from livekit.agents import function_tool, RunContext
from utils.common import (
    read_csv_file, filter_rows_by_field, get_latest_record, 
    get_records_by_status, create_error_response, create_success_response,
    validate_required_fields, get_file_path_safe
)
from utils.base_tool import CSVTool

class TDSEnquiryTool(CSVTool):
    def __init__(self):
        super().__init__("TDS Enquiry Tool")
    
    def process(self, opus_pc_id: str) -> Dict[str, Any]:
        error = validate_required_fields({"opus_pc_id": opus_pc_id}, ["opus_pc_id"])
        if error:
            return create_error_response(error)
        
        csv_result = self.read_csv_data("data/cash_transfer.csv")
        if not csv_result["success"]:
            return create_error_response("Cash transfer file not found", response_message="No cash transfer history found. Please contact support for TDS related queries.")
        
        rows = filter_rows_by_field(csv_result["data"], "opus_pc_id", opus_pc_id)
        if not rows:
            return create_error_response("No cash transfer records found for this Opus ID", response_message="No cash transfer history found. Please contact support for TDS related queries.")
        
        successful_transfers = get_records_by_status(rows, "Y")
        if not successful_transfers:
            return create_error_response("No successful cash transfer found", response_message="No successful cash transfer found. TDS information is only available for completed transactions.")
        
        recent_transfer = get_latest_record(successful_transfers)
        if not recent_transfer:
            return create_error_response("No successful cash transfer found", response_message="No successful cash transfer found. TDS information is only available for completed transactions.")
        
        is_compliant = (recent_transfer.get("compliant") or "").strip().upper() == "Y"
        
        if is_compliant:
            response_message = (
                f"10% amount is deducted as TDS for any transaction above Rs. 16,000. "
                f"In your recent successful transfer of {recent_transfer.get('points', '0')} points on {recent_transfer.get('created_at', '')}, "
                f"TDS of {recent_transfer.get('tds_percentage', '0')}% (Rs. {recent_transfer.get('tds', '0')}) was deducted, "
                f"and you received net amount of Rs. {recent_transfer.get('net_amount', '0')}."
            )
            tds_explanation = "Standard TDS deduction as per government regulations for transactions above Rs. 16,000"
        else:
            response_message = (
                f"Since you have not updated your PAN and Aadhar details, your account is not TDS compliant. "
                f"Therefore 20% of the amount will be deducted from each transaction. "
                f"In your recent successful transfer of {recent_transfer.get('points', '0')} points on {recent_transfer.get('created_at', '')}, "
                f"TDS of {recent_transfer.get('tds_percentage', '0')}% (Rs. {recent_transfer.get('tds', '0')}) was deducted, "
                f"and you received net amount of Rs. {recent_transfer.get('net_amount', '0')}. "
                f"To reduce TDS to 10%, please update your PAN and Aadhar details in your profile."
            )
            tds_explanation = "Higher TDS deduction due to incomplete KYC documentation (PAN/Aadhar not updated)"
        
        return create_success_response(
            opus_pc_id=opus_pc_id,
            recent_successful_transfer={
                "id": recent_transfer.get("id"),
                "transaction_id": recent_transfer.get("transaction_id"),
                "transfer_id": recent_transfer.get("transfer_id"),
                "points": recent_transfer.get("points"),
                "tds_amount": recent_transfer.get("tds"),
                "tds_percentage": recent_transfer.get("tds_percentage"),
                "net_amount": recent_transfer.get("net_amount"),
                "compliant": recent_transfer.get("compliant"),
                "created_at": recent_transfer.get("created_at"),
                "type": recent_transfer.get("type"),
            },
            tds_compliance={
                "is_compliant": is_compliant,
                "compliant_status": recent_transfer.get("compliant"),
                "explanation": tds_explanation,
            },
            response_message=response_message,
            recommendation=(
                "Update your PAN and Aadhar details in your profile to reduce TDS from 20% to 10%"
                if not is_compliant
                else "Your account is TDS compliant with standard 10% deduction"
            )
        )


def get_tds_enquiry_details(opus_pc_id: str) -> Dict[str, Any]:
    tool = TDSEnquiryTool()
    return tool.execute(opus_pc_id=opus_pc_id)

tds_enquiry_func = get_tds_enquiry_details

@function_tool()
async def tds_enquiry_tool(context: RunContext, opus_pc_id: str) -> dict:
    return tds_enquiry_func(opus_pc_id=opus_pc_id)

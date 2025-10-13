from typing import Dict, Any
from livekit.agents import function_tool, RunContext
from utils.common import (
    create_error_response, create_success_response, validate_required_fields,
    generate_id, get_current_timestamp
)
from utils.base_tool import JSONTool


class ComplaintManagerTool(JSONTool):
    def __init__(self):
        super().__init__("Complaint Manager Tool")
    
    def process(self, operation: str, **kwargs) -> Dict[str, Any]:
        if operation == "create_complaint":
            return self._create_complaint(**kwargs)
        elif operation == "create_enquiry":
            return self._create_enquiry(**kwargs)
        elif operation == "auto_create_complaint":
            return self._auto_create_complaint(**kwargs)
        elif operation == "check_existing_complaints":
            return self._check_existing_complaints(**kwargs)
        elif operation == "create_record_from_code_history":
            return self._create_record_from_code_history(**kwargs)
        elif operation == "create_record_from_account_block":
            return self._create_record_from_account_block(**kwargs)
        elif operation == "ensure_record_creation":
            return self._ensure_record_creation(**kwargs)
        else:
            return create_error_response(f"Unknown operation: {operation}")
    
    def _check_existing_complaints(self, opus_pc_id: str) -> Dict[str, Any]:
        """
        Checks for existing complaints/enquiries for a given Opus ID.
        Returns active complaints and their status.
        """
        error = validate_required_fields({"opus_pc_id": opus_pc_id}, ["opus_pc_id"])
        if error:
            return create_error_response(error)
        
        json_result = self.read_json_data("data/complaints.json")
        if "success" in json_result and not json_result["success"]:
            return json_result
        
        complaints_data = json_result.get("data")
        
        # Handle both array and object structures
        if isinstance(complaints_data, list):
            complaints_list = complaints_data
        elif isinstance(complaints_data, dict) and "complaints" in complaints_data:
            complaints_list = complaints_data["complaints"]
        else:
            return create_error_response("Invalid complaints file structure")
        
        # Filter complaints/enquiries for this Opus ID
        active_complaints = []
        for item in complaints_list:
            if item.get("opus_id", "").strip().upper() == opus_pc_id.strip().upper():
                # Check if it's active
                status = item.get("status", "").lower()
                if status in ["active", "open", "pending"]:
                    active_complaints.append({
                        "number": item.get("complaint_number") or item.get("enquiry_number"),
                        "type": item.get("type", "Unknown"),
                        "subject": item.get("subject", ""),
                        "status": status,
                        "created_date": item.get("created_date", ""),
                        "timeline_days": item.get("timeline_days", 0),
                        "is_complaint": "complaint_number" in item
                    })
        
        if not active_complaints:
            return create_success_response(
                opus_pc_id=opus_pc_id,
                has_active_complaints=False,
                active_complaints=[],
                message="No active complaints or enquiries found for this customer"
            )
        
        return create_success_response(
            opus_pc_id=opus_pc_id,
            has_active_complaints=True,
            active_complaints=active_complaints,
            message=f"Found {len(active_complaints)} active complaint(s)/enquiry(ies) for this customer"
        )
    
    def _create_complaint(self, opus_pc_id: str, complaint_type: str, description: str) -> Dict[str, Any]:
        error = validate_required_fields(
            {"opus_pc_id": opus_pc_id, "complaint_type": complaint_type, "description": description},
            ["opus_pc_id", "complaint_type", "description"]
        )
        if error:
            return create_error_response(error)
        
        json_result = self.read_json_data("data/complaints.json")
        # If success=False exists, it's an error response
        if "success" in json_result and not json_result["success"]:
            return json_result  # Return the error response as-is
        
        complaints_data = json_result.get("data")
        
        # Handle both array and object structures
        if isinstance(complaints_data, list):
            complaints_list = complaints_data
        elif isinstance(complaints_data, dict) and "complaints" in complaints_data:
            complaints_list = complaints_data["complaints"]
        else:
            return create_error_response("Invalid complaints file structure")
        
        complaint_id = generate_id()
        
        new_complaint = {
            "complaint_number": complaint_id,
            "opus_id": opus_pc_id,
            "type": complaint_type,
            "status": "active",
            "issue_description": description,
            "created_date": get_current_timestamp(),
            "timeline_days": 7,
            "priority": "standard",
            "category": "Painter/contractor Complaints",
            "sub_category": "Opus ID App",
            "escalation_level": "standard"
        }
        
        complaints_list.append(new_complaint)
        
        # Write back in the same structure
        write_data = complaints_list if isinstance(complaints_data, list) else complaints_data
        write_result = self.write_json_data("data/complaints.json", write_data)
        if not write_result["success"]:
            return create_error_response("Error saving complaint")
        
        return create_success_response(
            opus_pc_id=opus_pc_id,
            complaint_type=complaint_type,
            description=description,
            status="active",
            complaint_id=complaint_id,
            created_at=new_complaint["created_date"],
            timeline_days=7
        )
    
    def _create_enquiry(self, opus_pc_id: str, enquiry_type: str, description: str) -> Dict[str, Any]:
        error = validate_required_fields(
            {"opus_pc_id": opus_pc_id, "enquiry_type": enquiry_type, "description": description},
            ["opus_pc_id", "enquiry_type", "description"]
        )
        if error:
            return create_error_response(error)
        
        json_result = self.read_json_data("data/complaints.json")
        # If success=False exists, it's an error response
        if "success" in json_result and not json_result["success"]:
            return json_result  # Return the error response as-is
        
        complaints_data = json_result.get("data")
        
        # Handle both array and object structures
        if isinstance(complaints_data, list):
            complaints_list = complaints_data
        elif isinstance(complaints_data, dict) and "complaints" in complaints_data:
            complaints_list = complaints_data["complaints"]
        else:
            return create_error_response("Invalid complaints file structure")
        
        enquiry_id = generate_id()
        
        new_enquiry = {
            "enquiry_number": enquiry_id,
            "opus_id": opus_pc_id,
            "type": "enquiry",
            "enquiry_type": enquiry_type,
            "status": "logged",
            "description": description,
            "created_date": get_current_timestamp(),
            "category": "General enquiries/Others",
            "sub_category": "Other Enquiries",
            "issue": "Become a Painter/Contractor"
        }
        
        complaints_list.append(new_enquiry)
        
        # Write back in the same structure
        write_data = complaints_list if isinstance(complaints_data, list) else complaints_data
        write_result = self.write_json_data("data/complaints.json", write_data)
        if not write_result["success"]:
            return create_error_response("Error saving enquiry")
        
        return create_success_response(
            opus_pc_id=opus_pc_id,
            enquiry_type=enquiry_type,
            description=description,
            status="logged",
            enquiry_id=enquiry_id,
            created_at=new_enquiry["created_date"]
        )
    
    def _auto_create_complaint(self, opus_pc_id: str, intent: str, customer_query: str) -> Dict[str, Any]:
        error = validate_required_fields(
            {"opus_pc_id": opus_pc_id, "intent": intent, "customer_query": customer_query},
            ["opus_pc_id", "intent", "customer_query"]
        )
        if error:
            return create_error_response(error)
        
        return self._create_complaint(
            opus_pc_id=opus_pc_id,
            complaint_type=intent,
            description=f"Auto-generated complaint for {intent}: {customer_query}"
        )
    
    def _create_record_from_code_history(self, opus_pc_id: str, code: str, points: int, status: str) -> Dict[str, Any]:
        error = validate_required_fields(
            {"opus_pc_id": opus_pc_id, "code": code, "points": points, "status": status},
            ["opus_pc_id", "code", "points", "status"]
        )
        if error:
            return create_error_response(error)
        
        record_id = generate_id()
        return create_success_response(
            opus_pc_id=opus_pc_id,
            code=code,
            points=points,
            status=status,
            record_id=record_id,
            created_at=get_current_timestamp()
        )
    
    def _create_record_from_account_block(self, opus_pc_id: str, block_reason: str) -> Dict[str, Any]:
        error = validate_required_fields(
            {"opus_pc_id": opus_pc_id, "block_reason": block_reason},
            ["opus_pc_id", "block_reason"]
        )
        if error:
            return create_error_response(error)
        
        record_id = generate_id()
        return create_success_response(
            opus_pc_id=opus_pc_id,
            block_reason=block_reason,
            record_id=record_id,
            created_at=get_current_timestamp()
        )
    
    def _ensure_record_creation(self, opus_pc_id: str, record_type: str, record_data: Dict[str, Any]) -> Dict[str, Any]:
        error = validate_required_fields(
            {"opus_pc_id": opus_pc_id, "record_type": record_type, "record_data": record_data},
            ["opus_pc_id", "record_type", "record_data"]
        )
        if error:
            return create_error_response(error)
        
        record_id = generate_id()
        return create_success_response(
            opus_pc_id=opus_pc_id,
            record_type=record_type,
            record_id=record_id,
            created_at=get_current_timestamp()
        )


def create_complaint_func(opus_pc_id: str, complaint_type: str, description: str) -> Dict[str, Any]:
    tool = ComplaintManagerTool()
    return tool.execute(operation="create_complaint", opus_pc_id=opus_pc_id, complaint_type=complaint_type, description=description)


def create_enquiry_func(opus_pc_id: str, enquiry_type: str, description: str) -> Dict[str, Any]:
    tool = ComplaintManagerTool()
    return tool.execute(operation="create_enquiry", opus_pc_id=opus_pc_id, enquiry_type=enquiry_type, description=description)


def auto_create_complaint_func(opus_pc_id: str, intent: str, customer_query: str) -> Dict[str, Any]:
    tool = ComplaintManagerTool()
    return tool.execute(operation="auto_create_complaint", opus_pc_id=opus_pc_id, intent=intent, customer_query=customer_query)


def create_record_from_code_history_func(opus_pc_id: str, code: str, points: int, status: str) -> Dict[str, Any]:
    tool = ComplaintManagerTool()
    return tool.execute(operation="create_record_from_code_history", opus_pc_id=opus_pc_id, code=code, points=points, status=status)


def create_record_from_account_block_func(opus_pc_id: str, block_reason: str) -> Dict[str, Any]:
    tool = ComplaintManagerTool()
    return tool.execute(operation="create_record_from_account_block", opus_pc_id=opus_pc_id, block_reason=block_reason)


def ensure_record_creation_func(opus_pc_id: str, record_type: str, record_data: Dict[str, Any]) -> Dict[str, Any]:
    tool = ComplaintManagerTool()
    return tool.execute(operation="ensure_record_creation", opus_pc_id=opus_pc_id, record_type=record_type, record_data=record_data)


@function_tool()
async def create_complaint_tool(context: RunContext, opus_pc_id: str, complaint_type: str, description: str) -> dict:
    """
    Creates a complaint for a customer.
    """
    return create_complaint_func(opus_pc_id=opus_pc_id, complaint_type=complaint_type, description=description)


@function_tool()
async def create_enquiry_tool(context: RunContext, opus_pc_id: str, enquiry_type: str, description: str) -> dict:
    """
    Creates an enquiry for a customer.
    """
    return create_enquiry_func(opus_pc_id=opus_pc_id, enquiry_type=enquiry_type, description=description)


@function_tool()
async def auto_create_complaint_tool(context: RunContext, opus_pc_id: str, intent: str, customer_query: str) -> dict:
    """
    Automatically creates a complaint for a customer based on their query.
    """
    return auto_create_complaint_func(opus_pc_id=opus_pc_id, intent=intent, customer_query=customer_query)


@function_tool()
async def create_record_from_code_history(context: RunContext, opus_pc_id: str, code: str, points: int, status: str) -> dict:
    """
    Creates a record from code history for a customer.
    """
    return create_record_from_code_history_func(opus_pc_id=opus_pc_id, code=code, points=points, status=status)


@function_tool()
async def create_record_from_account_block(context: RunContext, opus_pc_id: str, block_reason: str) -> dict:
    """
    Creates a record from account block for a customer.
    """
    return create_record_from_account_block_func(opus_pc_id=opus_pc_id, block_reason=block_reason)


@function_tool()
async def ensure_record_creation_tool(context: RunContext, opus_pc_id: str, record_type: str, record_data: dict) -> dict:
    """
    Ensures the creation of a record for a customer.
    """
    return ensure_record_creation_func(opus_pc_id=opus_pc_id, record_type=record_type, record_data=record_data)


def check_existing_complaints_func(opus_pc_id: str) -> Dict[str, Any]:
    tool = ComplaintManagerTool()
    return tool.execute(operation="check_existing_complaints", opus_pc_id=opus_pc_id)


@function_tool()
async def check_existing_complaints_tool(context: RunContext, opus_pc_id: str) -> dict:
    """
    Checks for existing active complaints or enquiries for a customer by their Opus ID.
    Returns a list of active complaints/enquiries with their numbers, status, and timeline.
    Use this BEFORE creating a new complaint to avoid duplicates.
    """
    return check_existing_complaints_func(opus_pc_id=opus_pc_id)
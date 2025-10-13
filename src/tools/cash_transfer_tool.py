from datetime import datetime
from typing import Any, Dict, List, Optional
from livekit.agents import function_tool, RunContext
from utils.common import (
    read_csv_file, filter_rows_by_field, get_latest_record, get_records_by_status,
    create_error_response, create_success_response, validate_required_fields,
    parse_datetime, to_int, sort_key
)
from utils.base_tool import CSVTool


TYPE_LABELS = {"U": "UPI transaction", "B": "Bank Transfer"}
STATUS_LABELS = {"P": "Pending", "Y": "Success", "N": "Failed", "R": "Rejected"}


class CashTransferTool(CSVTool):
    def __init__(self):
        super().__init__("Cash Transfer Tool")
    
    def process(self, opus_pc_id: str, limit: int = 3) -> Dict[str, Any]:
        error = validate_required_fields({"opus_pc_id": opus_pc_id}, ["opus_pc_id"])
        if error:
            return create_error_response(error)
        
        csv_result = self.read_csv_data("data/cash_transfer.csv")
        if not csv_result["success"]:
            return create_error_response("Cash transfer file not found")
        
        rows = filter_rows_by_field(csv_result["data"], "opus_pc_id", opus_pc_id)
        if not rows:
            return create_success_response(
                opus_pc_id=opus_pc_id,
                entries=[],
                summary={"total_records": 0, "counts_by_status": {}, "latest": None},
                message="No prior cash transfers found for this Opus ID.",
                point_balance=None,
                point_balance_meta={"source": None, "as_of": None},
                redemption_eligibility=self._get_eligibility_info([], 0),
                advice=[],
                latest_non_accepted_transfer=None
            )
        
        sorted_rows = sorted(rows, key=sort_key, reverse=True)
        limited_rows = sorted_rows[:max(1, int(limit))]
        
        entries = [self._format_entry(row) for row in limited_rows]
        summary = self._create_summary(limited_rows)
        point_balance_info = self._compute_point_balance(opus_pc_id)
        # Ensure balance is an int, default to 0 if None
        balance = point_balance_info.get("balance")
        balance = balance if balance is not None else 0
        eligibility_info = self._get_eligibility_info(rows, balance)
        advice = self._generate_advice(eligibility_info, rows)
        latest_non_accepted = self._get_latest_non_accepted(rows)
        
        message = self._create_message(summary, eligibility_info, latest_non_accepted)
        
        return create_success_response(
            opus_pc_id=opus_pc_id,
            entries=entries,
            summary=summary,
            message=message,
            point_balance=point_balance_info.get("balance"),
            point_balance_meta={"source": point_balance_info.get("source"), "as_of": point_balance_info.get("as_of")},
            redemption_eligibility=eligibility_info,
            advice=advice,
            latest_non_accepted_transfer=latest_non_accepted
        )
    
    def _format_entry(self, row: Dict[str, str]) -> Dict[str, Any]:
        type_code = (row.get("type") or "").strip().upper()
        status_code = (row.get("status") or "").strip().upper()
        
        return {
            "id": row.get("id"),
            "transaction_id": row.get("transaction_id"),
            "transfer_id": row.get("transfer_id"),
            "opus_pc_id": row.get("opus_pc_id"),
            "type": type_code,
            "type_label": TYPE_LABELS.get(type_code, "Unknown"),
            "points": row.get("points"),
            "status": status_code,
            "status_label": STATUS_LABELS.get(status_code, "Unknown"),
            "reason": row.get("reason"),
            "reason_message": row.get("reason_message"),
            "created_at": row.get("created_at"),
            "updated_at": row.get("updated_at"),
            "tds": row.get("tds"),
            "tds_percentage": row.get("tds_percentage"),
            "net_amount": row.get("net_amount"),
            "reference": None
        }
    
    def _create_summary(self, rows: List[Dict[str, str]]) -> Dict[str, Any]:
        counts_by_status = {}
        for row in rows:
            status = (row.get("status") or "").strip().upper()
            counts_by_status[status] = counts_by_status.get(status, 0) + 1
        
        latest_block = None
        if rows:
            latest = rows[0]
            latest_block = {
                "status": latest.get("status"),
                "status_label": STATUS_LABELS.get((latest.get("status") or "").strip().upper(), "Unknown"),
                "type": latest.get("type"),
                "type_label": TYPE_LABELS.get((latest.get("type") or "").strip().upper(), "Unknown"),
                "points": latest.get("points"),
                "created_at": latest.get("created_at"),
            }
        
        return {
            "total_records": len(rows),
            "counts_by_status": {
                code: {"count": count, "label": STATUS_LABELS.get(code, "Unknown")} 
                for code, count in counts_by_status.items()
            },
            "latest": latest_block,
        }
    
    def _compute_point_balance(self, opus_pc_id: str) -> Dict[str, Any]:
        result = {"balance": None, "source": None, "as_of": None}
        
        try:
            csv_result = self.read_csv_data("data/point_history.csv")
            if not csv_result["success"]:
                return result
            
            rows = filter_rows_by_field(csv_result["data"], "opus_pc_id", opus_pc_id)
            if not rows:
                return result
            
            sorted_rows = sorted(rows, key=lambda r: parse_datetime(r.get("created_at", "")) or datetime.min, reverse=True)
            
            for row in sorted_rows:
                balance = (row.get("balance") or "").strip()
                if balance != "":
                    # Convert balance string to int for calculations
                    try:
                        result["balance"] = int(balance)
                    except (ValueError, TypeError):
                        result["balance"] = 0
                    result["source"] = "balance_field"
                    result["as_of"] = row.get("created_at")
                    break
            
        except Exception:
            pass
        
        return result
    
    def _get_eligibility_info(self, rows: List[Dict[str, str]], current_balance: int) -> Dict[str, Any]:
        # Ensure current_balance is an int
        try:
            current_balance = int(current_balance) if current_balance is not None else 0
        except (ValueError, TypeError):
            current_balance = 0
        
        successful_rows = get_records_by_status(rows, "Y")
        is_first_redemption = len(successful_rows) == 0
        # ALL redemptions require minimum 5000 points
        required_min_points = 5000
        meets_min_requirement = current_balance >= required_min_points
        missing_points = required_min_points - current_balance if current_balance < required_min_points else 0
        
        latest_success = None
        if successful_rows:
            latest_success_row = get_latest_record(successful_rows)
            if latest_success_row:
                latest_success = {
                    "id": latest_success_row.get("id"),
                    "transaction_id": latest_success_row.get("transaction_id"),
                    "transfer_id": latest_success_row.get("transfer_id"),
                    "points": latest_success_row.get("points"),
                    "type": latest_success_row.get("type"),
                    "created_at": latest_success_row.get("created_at"),
                }
        
        return {
            "is_first_redemption": is_first_redemption,
            "required_min_points": required_min_points,
            "current_balance": current_balance,
            "meets_min_requirement": meets_min_requirement,
            "missing_points": missing_points,
            "latest_successful_transfer": latest_success,
            "successful_transfer_count": len(successful_rows),
            "message": f"Balance {current_balance}. Minimum required is {required_min_points} ({'first' if is_first_redemption else 'repeat'} redemption). Status: {'Eligible' if meets_min_requirement else f'Insufficient by {missing_points} points'}."
        }
    
    def _generate_advice(self, eligibility_info: Dict[str, Any], rows: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        advice = []
        
        if not eligibility_info["meets_min_requirement"]:
            advice.append({
                "type": "INSUFFICIENT_POINTS",
                "first_time": eligibility_info["is_first_redemption"],
                "required_min_points": eligibility_info["required_min_points"],
                "current_balance": eligibility_info["current_balance"],
                "missing_points": eligibility_info["missing_points"],
                "next_action": "create_enquiry_for_minimum_points_guidance",
            })
        else:
            advice.append({
                "type": "POINTS_SUFFICIENT",
                "first_time": eligibility_info["is_first_redemption"],
                "required_min_points": eligibility_info["required_min_points"],
                "current_balance": eligibility_info["current_balance"],
                "next_action": "proceed_with_redemption_checks",
            })
        
        return advice
    
    def _get_latest_non_accepted(self, rows: List[Dict[str, str]]) -> Optional[Dict[str, Any]]:
        non_accepted_statuses = {"P", "N", "R"}
        for row in rows:
            status = (row.get("status") or "").strip().upper()
            if status in non_accepted_statuses:
                return {
                    "id": row.get("id"),
                    "transaction_id": row.get("transaction_id"),
                    "transfer_id": row.get("transfer_id"),
                    "status": status,
                    "status_label": STATUS_LABELS.get(status, "Unknown"),
                    "reason": row.get("reason"),
                    "reason_message": row.get("reason_message"),
                    "type": row.get("type"),
                    "created_at": row.get("created_at"),
                    "updated_at": row.get("updated_at"),
                }
        return None
    
    def _create_message(self, summary: Dict[str, Any], eligibility_info: Dict[str, Any], latest_non_accepted: Optional[Dict[str, Any]]) -> str:
        if summary["latest"] is not None:
            latest = summary["latest"]
            message = f"Latest transfer: {latest['type_label']} of {latest['points']} points is {latest['status_label']} on {latest['created_at']}."
        else:
            message = "No prior cash transfers found for this Opus ID."
        
        eligibility_message = eligibility_info["message"]
        
        non_accepted_snippet = ""
        if latest_non_accepted:
            status_label = latest_non_accepted.get("status_label")
            reason_msg = (latest_non_accepted.get("reason_message") or latest_non_accepted.get("reason") or "No reason provided").strip()
            when = latest_non_accepted.get("created_at")
            non_accepted_snippet = f" Last attempt status: {status_label}. Reason: {reason_msg}. Date: {when}."
        
        return f"{message} {eligibility_message}{non_accepted_snippet}".strip()


def get_cash_transfer_history(opus_pc_id: str, limit: int = 3) -> Dict[str, Any]:
    tool = CashTransferTool()
    return tool.execute(opus_pc_id=opus_pc_id, limit=limit)


cash_transfer_history_func = get_cash_transfer_history

@function_tool()
async def cash_transfer_history_tool(context: RunContext, opus_pc_id: str, limit: int = 3) -> dict:
    """Get cash transfer history and point balance for redemption checks."""
    return cash_transfer_history_func(opus_pc_id=opus_pc_id, limit=limit)
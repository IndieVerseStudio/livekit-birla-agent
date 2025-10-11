"""
Common utilities for tools
"""
import csv
import os
import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Union, Callable
from utils.helper import get_file_path


def parse_datetime(value: str) -> Optional[datetime]:
    """Parse CSV datetime like '11/08/25 10:50'. Return None if unknown."""
    if not value or not value.strip():
        return None
    
    patterns = ["%d/%m/%y %H:%M:%S", "%d/%m/%y %H:%M"]
    for pattern in patterns:
        try:
            return datetime.strptime(value.strip(), pattern)
        except Exception:
            continue
    return None


def to_int(value: Optional[str]) -> int:
    """Convert string to int, return 0 if conversion fails."""
    try:
        if not value or value == "":
            return 0
        return int(float(value))
    except Exception:
        return 0


def sort_key(row: Dict[str, str]) -> tuple:
    """Sort primarily by created_at, then updated_at, then id (desc)."""
    return (
        parse_datetime(row.get("created_at", "")) or parse_datetime(row.get("updated_at", "")),
        parse_datetime(row.get("updated_at", "")),
        to_int(row.get("id")),
    )


def read_csv_file(file_path: str) -> List[Dict[str, str]]:
    """Read CSV file and return list of dictionaries."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    rows = []
    with open(file_path, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            rows.append(row)
    return rows


def read_json_file(file_path: str) -> Dict[str, Any]:
    """Read JSON file and return dictionary."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)


def write_json_file(file_path: str, data: Dict[str, Any]) -> None:
    """Write dictionary to JSON file."""
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def filter_rows_by_field(rows: List[Dict[str, str]], field: str, value: str) -> List[Dict[str, str]]:
    """Filter rows by field value."""
    return [row for row in rows if (row.get(field) or "").strip() == value]


def find_row_by_field(rows: List[Dict[str, str]], field: str, value: str) -> Optional[Dict[str, str]]:
    """Find first row matching field value."""
    for row in rows:
        if (row.get(field) or "").strip() == value:
            return row
    return None


def create_error_response(error_message: str, **kwargs) -> Dict[str, Any]:
    """Create standardized error response."""
    response = {"success": False, "error": error_message}
    response.update(kwargs)
    return response


def create_success_response(**kwargs) -> Dict[str, Any]:
    """Create standardized success response."""
    response = {"success": True}
    response.update(kwargs)
    return response


def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> Optional[str]:
    """Validate that required fields are present and not empty."""
    for field in required_fields:
        if not data.get(field) or str(data.get(field)).strip() == "":
            return f"{field.replace('_', ' ').title()} is required"
    return None


def normalize_phone_number(phone: str) -> str:
    """Normalize phone number by removing non-digits."""
    return ''.join(filter(str.isdigit, phone))


def normalize_opus_id(opus_id: str) -> str:
    """Normalize Opus ID to standard format."""
    if not opus_id:
        return ""
    return opus_id.strip().upper()


def safe_file_operation(operation: Callable, error_message: str) -> Dict[str, Any]:
    """Safely execute file operation with error handling."""
    try:
        return operation()
    except FileNotFoundError as e:
        return create_error_response(f"{error_message}: {str(e)}")
    except Exception as e:
        return create_error_response(f"Error: {str(e)}")


def get_latest_record(rows: List[Dict[str, str]], sort_field: str = "created_at") -> Optional[Dict[str, str]]:
    """Get the latest record based on sort field."""
    if not rows:
        return None
    
    sorted_rows = sorted(rows, key=lambda r: parse_datetime(r.get(sort_field, "")) or datetime.min, reverse=True)
    return sorted_rows[0]


def get_records_by_status(rows: List[Dict[str, str]], status: str) -> List[Dict[str, str]]:
    """Get records with specific status."""
    return [row for row in rows if (row.get("status") or "").strip().upper() == status.upper()]


def generate_id() -> str:
    """Generate unique ID."""
    return str(int(datetime.now().timestamp() * 1000))


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    return datetime.now().isoformat() + "Z"


def clean_string(value: Optional[str]) -> str:
    """Clean and normalize string value."""
    if not value:
        return ""
    return str(value).strip()


def is_valid_indian_phone(phone: str) -> bool:
    """Check if phone number is valid Indian mobile number."""
    clean_phone = normalize_phone_number(phone)
    
    if len(clean_phone) != 10:
        return False
    
    if clean_phone.startswith('0') or clean_phone.startswith('1'):
        return False
    
    return clean_phone[0] in '6789'


def format_phone_number(phone: str) -> str:
    """Format phone number with country code."""
    clean_phone = normalize_phone_number(phone)
    if len(clean_phone) == 10:
        return f"+91{clean_phone}"
    return phone


def get_file_path_safe(filename: str) -> str:
    """Safely get file path using helper."""
    try:
        return get_file_path(filename)
    except Exception:
        return filename

"""
Valid Code Checker Tool
Checks if a QR code exists in the valid_codes.csv (list of legitimate Birla Opus codes)
"""

import csv
import os
import logging
from typing import Dict
from livekit.agents import function_tool, RunContext

logger = logging.getLogger(__name__)


def get_file_path(relative_path: str) -> str:
    """Get absolute file path from relative path"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(current_dir))
    return os.path.join(project_root, relative_path)


def _load_valid_codes() -> set:
    """Load valid codes from CSV file."""
    valid_codes_path = get_file_path("data/valid_codes.csv")
    valid_codes = set()
    if not os.path.exists(valid_codes_path):
        logger.error(f"Valid codes file not found: {valid_codes_path}")
        return valid_codes
    try:
        with open(valid_codes_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                code = row.get("valid_code", "").strip()
                if code:
                    valid_codes.add(code)
    except Exception as e:
        logger.error(f"Error loading valid codes: {str(e)}")
        return valid_codes
    return valid_codes


@function_tool()
async def check_valid_code_tool(
    context: RunContext,
    coupon_code: str
) -> dict:
    """Check if a QR/barcode exists in the list of valid Birla Opus codes.
    
    Use this ONLY when user manually provides a code to check if it's a legitimate Birla Opus code.
    This does NOT check scan history - only validates if the code is in the master valid codes list.
    
    Args:
        coupon_code: The QR/barcode to validate (e.g., "LOYKFIWKESVR", "CASHTEST12345"). Required.
    
    Returns:
        Dict with:
            - valid (bool): True if code exists in valid_codes.csv, False otherwise
            - coupon_code (str): The code that was checked
            - message (str): Human-readable result message
    
    Example:
        check_valid_code_tool("LOYKFIWKESVR")
        Returns: {
            "valid": True,
            "coupon_code": "LOYKFIWKESVR",
            "message": "Code is a valid Birla Opus code"
        }
    """
    if not coupon_code:
        return {
            "valid": False,
            "error": "No coupon code provided",
            "message": "Code is required for validation"
        }
    
    # Normalize the code (uppercase, remove spaces)
    code_normalized = coupon_code.upper().replace(" ", "").strip()
    
    try:
        valid_codes = _load_valid_codes()
        
        if code_normalized in valid_codes:
            return {
                "valid": True,
                "coupon_code": code_normalized,
                "message": "Code is a valid Birla Opus code"
            }
        else:
            return {
                "valid": False,
                "coupon_code": code_normalized,
                "message": "Code not found in valid codes list"
            }
    
    except Exception as e:
        logger.error(f"Error checking valid code: {str(e)}")
        return {
            "valid": False,
            "coupon_code": code_normalized,
            "error": f"Validation error: {str(e)}",
            "message": "Unable to validate code due to system error"
        }


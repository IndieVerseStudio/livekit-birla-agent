"""
Tool to check if a QR code has exactly 12 characters (contractor code).
Used to prevent painters from scanning contractor codes.
"""

from livekit.agents import function_tool, RunContext


@function_tool()
async def check_code_length_tool(
    context: RunContext,
    coupon_code: str
) -> dict:
    """
    Check if the provided code has exactly 12 characters.
    
    Returns:
        dict: {
            "code": str - the code that was checked
            "length": int - actual length of the code
            "is_12_digit": bool - True if exactly 12 characters, False otherwise
            "message": str - human readable message
        }
    """
    try:
        # Remove any spaces and convert to uppercase
        clean_code = coupon_code.strip().replace(" ", "").upper()
        code_length = len(clean_code)
        is_12_digit = (code_length == 12)
        
        return {
            "code": clean_code,
            "length": code_length,
            "is_12_digit": is_12_digit,
            "message": f"Code '{clean_code}' has {code_length} characters. {'This is a 12-digit contractor code.' if is_12_digit else 'This is NOT a 12-digit code.'}"
        }
    except Exception as e:
        return {
            "code": coupon_code,
            "length": 0,
            "is_12_digit": False,
            "message": f"Error checking code length: {str(e)}"
        }


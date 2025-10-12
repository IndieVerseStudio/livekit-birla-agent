import csv
import os
import re
from typing import Dict, Any, List
from livekit.agents import function_tool, RunContext

def _get_data_file_path() -> str:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(current_dir))
    return os.path.join(project_root, "data", "mock.csv")

def _normalize_opus_id(opus_id: str) -> str:
    """
    Normalize Opus ID to standard format PC-XXXXXX.
    
    Handles various input formats:
    - "PC 0 2 3 4 5 6" → "PC-023456"
    - "PC023456" → "PC-023456"
    - "PC-023456" → "PC-023456"
    - "pc 023456" → "PC-023456"
    - "PC zero two three four five six" → "PC-023456"
    - "p c zero twothree fourzero one" → "PC-023401" (handles concatenated words from STT)
    
    Args:
        opus_id: Raw Opus ID string from user input
        
    Returns:
        Normalized Opus ID in format PC-XXXXXX
    """
    if not opus_id:
        return opus_id
    
    # Convert to lowercase for word matching
    opus_id_lower = opus_id.lower().strip()
    
    # Number word to digit mapping - ordered from longest to shortest to handle overlaps
    word_to_digit = [
        ('seven', '7'),
        ('eight', '8'), ('ate', '8'),
        ('three', '3'), ('tree', '3'),
        ('zero', '0'), ('oh', '0'),
        ('nine', '9'), ('niner', '9'),
        ('four', '4'), ('fore', '4'), ('for', '4'),
        ('five', '5'),
        ('six', '6'), ('siks', '6'),
        ('one', '1'), ('won', '1'),
        ('two', '2'), ('too', '2'), ('to', '2'),
        ('o', '0'),  # Single letter O last to avoid replacing in "four"
    ]
    
    # Replace number words with digits using a delimiter to avoid re-matching
    # First pass: replace all number words with a placeholder pattern
    for word, digit in word_to_digit:
        # Use a placeholder that won't be in the original string
        opus_id_lower = opus_id_lower.replace(word, f' {digit} ')
    
    # Clean up extra spaces
    opus_id_lower = ' '.join(opus_id_lower.split())
    
    # Now convert to uppercase for prefix extraction
    opus_id_processed = opus_id_lower.upper()
    
    # Extract the prefix (PC, PT, TC, etc.) and the numeric part separately
    # Allow single or double letter prefix
    match = re.match(r'^([A-Z]{1,2})[^0-9]*(.*)$', opus_id_processed)
    
    if not match:
        # If no valid prefix found, return as-is
        return opus_id.upper()
    
    prefix = match.group(1)  # e.g., "PC" or "T" (from "TC")
    rest = match.group(2)     # e.g., "0 2 3 4 5 6" or "023456"
    
    # Handle single-letter prefix (e.g., "T" from "TC")
    if len(prefix) == 1:
        # Check if there's a C after it
        if rest and rest[0] == 'C':
            prefix = prefix + 'C'
            rest = rest[1:]
    
    # Ensure prefix is exactly 2 letters, default to PC if needed
    if len(prefix) != 2:
        prefix = 'PC'
    
    # Extract only digits from the rest
    digits = ''.join(filter(str.isdigit, rest))
    
    # If we have fewer than 6 digits, pad with leading zeros
    # If we have more than 6 digits, take only the first 6
    if len(digits) < 6:
        digits = digits.zfill(6)
    elif len(digits) > 6:
        digits = digits[:6]
    
    # Construct normalized ID
    normalized = f"{prefix}-{digits}"
    
    return normalized
    

# All the field are harcoded now cause in future we will rely on api call, so no need to refactor this for now
def _find_customers(key: str, value: str) -> List[Dict[str, Any]]:
    data_file = _get_data_file_path()
    if not os.path.exists(data_file):
        raise FileNotFoundError(f"Customer data file not found at {data_file}")

    accounts = []
    with open(data_file, 'r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            if key == 'mobile_number':
                row_value = ''.join(filter(str.isdigit, row.get(key, '')))
                if row_value == value:
                    accounts.append({
                        "opus_id": row.get('opus_id', ''),
                        "name": f"{row.get('first_name', '')} {row.get('last_name', '')}".strip(),
                        "email": row.get('email', ''),
                        "kyc_status": row.get('kyc_status', ''),
                        "account_status": row.get('status', ''),
                        "data_created": row.get('data_created', '')
                    })
            else:
                row_value = row.get(key, '')
                if row_value.lower() == value.lower():
                    accounts.append({
                        "opus_id": row.get('opus_id', ''),
                        "name": f"{row.get('first_name', '')} {row.get('last_name', '')}".strip(),
                        "email": row.get('email', ''),
                        "kyc_status": row.get('kyc_status', ''),
                        "account_status": row.get('status', ''),
                        "data_created": row.get('data_created', '')
                    })
    return accounts

@function_tool()
async def customer_lookup_tool(context: RunContext, mobile_number: str) -> str:
    """Looks up customer details using their 10-digit mobile number."""
    try:
        clean_phone = ''.join(filter(str.isdigit, mobile_number))
        if len(clean_phone) != 10:
            return "Invalid phone number format. Please provide a 10-digit phone number."

        accounts = _find_customers('mobile_number', clean_phone)

        if not accounts:
            return f"PHONE_LOOKUP_FAILED: No accounts found for mobile number {mobile_number}. Please ask customer for their Opus ID for verification."
        
        return f"Found {len(accounts)} account(s): {accounts}. Multiple accounts: {len(accounts) > 1}."

    except Exception as e:
        return f"An error occurred during customer lookup: {str(e)}"

@function_tool()
async def customer_lookup_by_opus_id_tool(context: RunContext, opus_id: str) -> str:
    """
    Looks up customer details using their Opus ID.
    
    Accepts Opus ID in various formats:
    - PC-023456 (standard)
    - PC023456 (without hyphen)
    - PC 0 2 3 4 5 6 (spoken format with spaces)
    - pc 023456 (lowercase)
    
    All formats are automatically normalized to PC-XXXXXX standard format.
    """
    try:
        if not opus_id:
            return "Opus ID was not provided."

        # Normalize the Opus ID to standard format
        normalized_opus_id = _normalize_opus_id(opus_id)
        
        # Try to find with normalized ID first
        accounts = _find_customers('opus_id', normalized_opus_id)

        # If not found with normalized ID, try original format as fallback
        if not accounts:
            accounts = _find_customers('opus_id', opus_id)

        if not accounts:
            return f"No account found for Opus ID {opus_id} (normalized: {normalized_opus_id}). Please verify the Opus ID is correct."
        
        return f"Found account: {accounts[0]}."

    except Exception as e:
        return f"An error occurred during customer lookup by Opus ID: {str(e)}"
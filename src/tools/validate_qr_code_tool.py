"""
QR Code Validation Tool
Checks if a QR code exists in the reference database (code_history_reference.csv)
"""

import csv
import os
import logging
from typing import Dict, Optional
from livekit.agents import function_tool

logger = logging.getLogger(__name__)


class QRCodeValidator:
    """Validates QR codes against the reference database"""
    
    def __init__(self):
        # Get the path to code_history_reference.csv
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        self.reference_file = os.path.join(project_root, 'data', 'code_history_reference.csv')
        
        if not os.path.exists(self.reference_file):
            logger.error(f"Reference file not found: {self.reference_file}")
    
    def validate_code(self, coupon_code: str) -> Dict:
        """
        Check if a QR code exists in the reference database.
        
        Args:
            coupon_code: The QR code to validate (e.g., "LOY4KFIWKESVR", "CASHDPBHSAHXTH")
        
        Returns:
            Dict with:
                - found (bool): Whether the code was found
                - product_name (str): Product name if found
                - pack_size (str): Pack size extracted from product name if found
                - coupon_url (str): QR code URL if found
        """
        
        if not coupon_code:
            return {
                "found": False,
                "error": "No coupon code provided"
            }
        
        # Normalize the coupon code (uppercase, remove spaces)
        coupon_code_normalized = coupon_code.upper().replace(" ", "")
        
        try:
            with open(self.reference_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    # Extract coupon code from coupon_url
                    # URL format: https://qrs.opus.example/COUPONCODE
                    coupon_url = row.get('coupon_url', '')
                    code_from_url = coupon_url.split('/')[-1] if '/' in coupon_url else ''
                    
                    if code_from_url == coupon_code_normalized:
                        product_name = row.get('product_sku_name', 'Unknown Product')
                        
                        # Extract pack size from product name
                        # Format: "Opus Interior Emulsion 10L" -> "10L"
                        pack_size = "Unknown Size"
                        if product_name:
                            parts = product_name.split()
                            # Look for size pattern (ends with L, kg, etc.)
                            for part in parts:
                                if any(part.endswith(unit) for unit in ['L', 'kg', 'KG', 'l']):
                                    pack_size = part
                                    break
                        
                        return {
                            "found": True,
                            "product_name": product_name,
                            "pack_size": pack_size,
                            "coupon_code": code_from_url,
                            "coupon_url": coupon_url
                        }
            
            # Code not found
            return {
                "found": False,
                "coupon_code": coupon_code_normalized,
                "message": "Code not found in reference database"
            }
            
        except FileNotFoundError:
            logger.error(f"Reference file not found: {self.reference_file}")
            return {
                "found": False,
                "error": "Reference database not available"
            }
        except Exception as e:
            logger.error(f"Error validating code: {str(e)}")
            return {
                "found": False,
                "error": f"Validation error: {str(e)}"
            }


# Create a global validator instance
_validator = QRCodeValidator()


@function_tool()
def validate_qr_code_tool(coupon_code: str) -> Dict:
    """
    Validate if a QR code exists in the Birla Opus reference database.
    
    Use this tool to check if a customer-provided code is a valid Birla Opus code.
    This does NOT check scan history - only validates if the code exists.
    
    Args:
        coupon_code: The QR code to validate (e.g., "LOY4KFIWKESVR", "CASHDPBHSAHXTH")
    
    Returns:
        Dictionary with validation result:
        - found (bool): True if code exists, False otherwise
        - product_name (str): Product name if found
        - pack_size (str): Pack size if found
        - coupon_code (str): Normalized coupon code
    
    Example:
        validate_qr_code_tool("LOY4KFIWKESVR")
        Returns: {
            "found": True,
            "product_name": "Opus Gloss Enamel 1L",
            "pack_size": "1L",
            "coupon_code": "LOY4KFIWKESVR"
        }
    """
    return _validator.validate_code(coupon_code)


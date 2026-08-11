"""Quick test to verify encoding fix"""
import sys
from validate_position_independent_full import safe_print

# Test safe_print with various characters
safe_print("="*50)
safe_print("Testing encoding...")
safe_print("Status: [OK]")
safe_print("Status: [FAIL]")
safe_print("Result: PASS")
safe_print("Result: FAIL")
safe_print("="*50)
safe_print("\nEncoding test completed successfully!")

"""
interactive_mapper.py — Runtime CLI mapping system.
Allows user to map unknown Excel columns dynamically to CSS selectors.
"""

def prompt_mapping(column_name: str) -> str:
    """
    Prompt the user to provide a CSS selector (or skip) for an unknown column.
    Provides a clean UI-like experience in the terminal.
    """
    print("\n" + "═" * 50)
    print(f"  🔍 UNKNOWN COLUMN DETECTED: '{column_name}'")
    print("  To map this column to a form field, enter the CSS selector.")
    print("  Leave blank and press [Enter] to ignore this column.")
    print("═" * 50)
    
    selector = input("  > Selector: ").strip()
    
    if selector:
        print(f"  ✅ Mapped '{column_name}' → {selector}\n")
    else:
        print(f"  ⏩ Skipping column '{column_name}'\n")
        
    return selector

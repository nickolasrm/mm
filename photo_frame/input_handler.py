"""Date input parsing and validation.

Handles keyboard input for date entry in the format MM/YYYY and validation.
"""
from datetime import datetime
from typing import Optional, Tuple


class DateInputParser:
    """Parses and validates date input in MM/YYYY format.
    
    Single responsibility: handle the complex state machine for accepting
    month and year input with validation rules.
    """
    
    MIN_YEAR = 2018
    
    def __init__(self):
        """Initialize an empty input buffer."""
        self._input_buf = ''
    
    def get_input(self) -> str:
        """Return the current input buffer."""
        return self._input_buf
    
    def clear(self) -> None:
        """Clear the input buffer."""
        self._input_buf = ''
    
    def add_char(self, ch: str) -> bool:
        """Process a single character input.
        
        Returns True if the character was accepted, False if rejected.
        Updates the internal buffer as needed.
        
        Args:
            ch: A single character ('0'-'9' or '/').
        
        Returns:
            True if character was accepted, False otherwise.
        """
        if not ch:
            return False
        
        is_digit = ch.isdigit()
        is_slash = (ch == '/')
        
        if not (is_digit or is_slash):
            return False
        
        digits = ''.join(c for c in self._input_buf if c.isdigit())
        has_slash = '/' in self._input_buf
        
        if is_slash:
            # Accept slash only with exactly 2 month digits and no existing slash
            if len(digits) == 2 and not has_slash:
                self._input_buf += '/'
                return True
            return False
        
        if is_digit:
            if not has_slash:
                # Typing month before slash
                if len(digits) == 0:
                    # First digit: only 0 or 1 allowed
                    if ch not in ('0', '1'):
                        return False
                    self._input_buf += ch
                    return True
                elif len(digits) == 1:
                    # Second digit: validate month and auto-insert slash
                    month_str = digits + ch
                    try:
                        month_val = int(month_str)
                    except Exception:
                        return False
                    if 1 <= month_val <= 12:
                        self._input_buf += ch
                        self._input_buf += '/'  # Auto-insert slash
                        return True
                    else:
                        return False
                # Ignore extra digits before slash
                return False
            else:
                # Typing year after slash
                parts = self._input_buf.split('/')
                after = parts[1] if len(parts) > 1 else ''
                if len(after) < 4:
                    after_new = after + ch
                    pad = 4 - len(after_new)
                    try:
                        min_year = int(after_new + ('0' * pad))
                        max_year = int(after_new + ('9' * pad))
                    except Exception:
                        return False
                    
                    cur_year = datetime.now().year
                    if max_year < self.MIN_YEAR or min_year > cur_year:
                        return False
                    
                    self._input_buf += ch
                    return True
        
        return False
    
    def backspace(self) -> None:
        """Remove the last character from the input buffer."""
        self._input_buf = self._input_buf[:-1]
    
    def is_complete(self) -> bool:
        """Check if a full date (MM/YYYY) has been entered.
        
        Returns:
            True if the input is exactly MM/YYYY format.
        """
        if len(self._input_buf) != 7:  # MM/YYYY
            return False
        parts = self._input_buf.split('/')
        if len(parts) != 2:
            return False
        month_str, year_str = parts
        if len(month_str) != 2 or len(year_str) != 4:
            return False
        try:
            int(month_str)
            int(year_str)
            return True
        except Exception:
            return False
    
    def parse_to_datetime(self) -> Optional[datetime]:
        """Parse the current input to a datetime object.
        
        Returns None if the input is not a complete or valid date.
        Uses the 15th of the month as the day.
        
        Returns:
            A datetime object for the 15th of the specified month/year,
            or None if the input is invalid.
        """
        if not self.is_complete():
            return None
        try:
            parts = self._input_buf.split('/')
            month = int(parts[0])
            year = int(parts[1])
            return datetime(year, month, 15)
        except Exception:
            return None

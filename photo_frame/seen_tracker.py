"""Seen tracking and eye indicator for viewed media.

Manages which media items have been viewed and displays a visual indicator.
"""
from PyQt6 import QtWidgets, QtGui, QtCore


class SeenTracker:
    """Tracks which media indices have been viewed.
    
    Provides a simple set-based interface to mark and query viewed media.
    """
    
    def __init__(self):
        """Initialize the tracker with an empty set."""
        self.seen = set()
    
    def mark_seen(self, index: int) -> None:
        """Mark a media index as seen."""
        self.seen.add(index)
    
    def is_seen(self, index: int) -> bool:
        """Check if a media index has been seen."""
        return index in self.seen


class EyeIndicator:
    """Visual indicator (emoji) showing if current media has been viewed.
    
    Displays an eye emoji in the top-right corner when media has been seen.
    """
    
    def __init__(self, parent_widget: QtWidgets.QWidget):
        """Initialize the eye indicator label.
        
        Args:
            parent_widget: The parent widget to attach the label to.
        """
        self._eye_label = QtWidgets.QLabel('👁️', parent_widget)
        self._eye_label.setStyleSheet('color: white; background: transparent;')
        eye_font = QtGui.QFont()
        eye_font.setPointSize(28)
        self._eye_label.setFont(eye_font)
        self._eye_label.setAlignment(
            QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignTop
        )
        self._eye_label.hide()
    
    def update_position(self, window_width: int, window_height: int) -> None:
        """Reposition the eye indicator for a given window size.
        
        Args:
            window_width: Width of the parent window.
            window_height: Height of the parent window.
        """
        margin = 16
        w = 48
        h = 48
        self._eye_label.setGeometry(window_width - w - margin, margin, w, h)
    
    def show_if_seen(self, is_seen: bool) -> None:
        """Show or hide the eye indicator based on seen status.
        
        Args:
            is_seen: Whether the current media has been viewed.
        """
        if is_seen:
            self._eye_label.show()
        else:
            self._eye_label.hide()
    
    def hide(self) -> None:
        """Hide the eye indicator."""
        self._eye_label.hide()
    
    def get_widget(self) -> QtWidgets.QLabel:
        """Return the underlying label widget."""
        return self._eye_label

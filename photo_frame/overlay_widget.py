"""Overlay widget for displaying input and confirmation messages.

Handles darkened background and centered text display for user feedback.
"""
from PyQt6 import QtWidgets, QtGui, QtCore
from datetime import datetime


class OverlayWidget:
    """Manages a darkened background and centered text overlay.
    
    Used for showing typed date input and confirmation messages.
    """
    
    def __init__(self, parent_widget: QtWidgets.QWidget):
        """Initialize the overlay components.
        
        Args:
            parent_widget: The parent widget to attach overlays to.
        """
        # Background overlay
        self._overlay_bg = QtWidgets.QWidget(parent_widget)
        self._overlay_bg.setStyleSheet('background-color: rgba(0,0,0,0.55);')
        self._overlay_bg.hide()
        
        # Text overlay
        self._overlay = QtWidgets.QLabel('', parent_widget)
        self._overlay.setStyleSheet('color: white; background-color: transparent;')
        font = QtGui.QFont()
        font.setBold(True)
        self._overlay.setFont(font)
        self._overlay.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self._overlay.hide()
    
    def update_position(self, window_width: int, window_height: int) -> None:
        """Reposition and resize overlay for a given window size.
        
        Args:
            window_width: Width of the parent window.
            window_height: Height of the parent window.
        """
        # Background fills entire window
        self._overlay_bg.setGeometry(0, 0, window_width, window_height)
        # Text centered vertically, 240px tall
        self._overlay.setGeometry(0, window_height // 2 - 120, window_width, 240)
    
    def show_input(self, text: str, window_width: int, window_height: int) -> None:
        """Display typed input text with dynamic font sizing.
        
        Args:
            text: The text to display.
            window_width: Width of the parent window.
            window_height: Height of the parent window.
        """
        self._overlay_bg.show()
        # Dynamic font sizing based on window
        size = max(48, min(200, int(min(window_width, window_height) * 0.12)))
        f = self._overlay.font()
        f.setPointSize(size)
        self._overlay.setFont(f)
        self._overlay.setText(text)
        self._overlay.show()
    
    def show_confirmation(
        self, date: datetime, window_width: int, window_height: int
    ) -> None:
        """Display a confirmation message with a full date.
        
        Args:
            date: The datetime to format and display.
            window_width: Width of the parent window.
            window_height: Height of the parent window.
        """
        self._overlay_bg.show()
        text = f"{date.day:02d} {date.strftime('%b')} {date.year}"
        size = max(36, min(160, int(min(window_width, window_height) * 0.12)))
        f = self._overlay.font()
        f.setPointSize(size)
        self._overlay.setFont(f)
        self._overlay.setText(text)
        self._overlay.show()
    
    def hide(self) -> None:
        """Hide both background and text overlays."""
        self._overlay.hide()
        self._overlay_bg.hide()
    
    def is_visible(self) -> bool:
        """Check if the overlay is currently visible."""
        return self._overlay_bg.isVisible()

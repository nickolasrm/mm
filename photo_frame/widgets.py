"""Custom Qt widgets for the photo frame application.

This module provides reusable, single-responsibility UI components.
"""
from PyQt6 import QtWidgets, QtCore, QtGui


class ClickableLabel(QtWidgets.QLabel):
    """A label that emits a signal when clicked.
    
    Useful for creating interactive elements in the UI that respond to mouse clicks.
    """
    clicked = QtCore.pyqtSignal()

    def __init__(self, *args, **kwargs):
        """Initialize the clickable label."""
        super().__init__(*args, **kwargs)

    def mousePressEvent(self, event):
        """Emit the clicked signal when the mouse is pressed."""
        try:
            self.clicked.emit()
        except Exception:
            pass

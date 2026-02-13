"""Timeline widget for navigating between previous, current, and next media.

Displays formatted dates and allows clicking to jump to nearby items.
"""
from PyQt6 import QtWidgets, QtGui, QtCore
from datetime import datetime
from typing import Callable, Optional

from photo_frame.widgets import ClickableLabel


class TimelineWidget:
    """Bottom-anchored timeline showing prev/current/next media items.
    
    Handles date formatting, click navigation, and seen status indicators.
    """
    
    def __init__(self, parent_widget: QtWidgets.QWidget):
        """Initialize the timeline widget.
        
        Args:
            parent_widget: The parent widget to attach the timeline to.
        """
        self._timeline = QtWidgets.QWidget(parent_widget)
        self._timeline.setStyleSheet('background-color: rgba(17,17,17,0.9);')
        self._timeline.setFixedHeight(120)
        
        # Layout and buttons
        tl_layout = QtWidgets.QHBoxLayout(self._timeline)
        tl_layout.setContentsMargins(24, 8, 24, 8)
        tl_layout.setSpacing(12)
        
        self._prev_btn = ClickableLabel('')
        self._cur_btn = ClickableLabel('')
        self._next_btn = ClickableLabel('')
        
        for lbl in (self._prev_btn, self._cur_btn, self._next_btn):
            lbl.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(
                'color: rgba(255,255,255,0.8); background: transparent; font-weight: bold;'
            )
            lbl.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.PointingHandCursor))
            lbl.setMinimumHeight(56)
        
        tl_layout.addStretch()
        tl_layout.addWidget(self._prev_btn, 1)
        tl_layout.addStretch()
        tl_layout.addWidget(self._cur_btn, 1)
        tl_layout.addStretch()
        tl_layout.addWidget(self._next_btn, 1)
        tl_layout.addStretch()
        
        self._timeline.hide()
    
    def update_position(self, window_width: int, window_height: int) -> None:
        """Reposition the timeline at the bottom of the window.
        
        Args:
            window_width: Width of the parent window.
            window_height: Height of the parent window.
        """
        self._timeline.setGeometry(
            0,
            window_height - self._timeline.height(),
            window_width,
            self._timeline.height(),
        )
    
    def connect_clicks(
        self,
        on_prev: Callable[[], None],
        on_cur: Callable[[], None],
        on_next: Callable[[], None],
    ) -> None:
        """Connect click handlers to the three timeline buttons.
        
        Args:
            on_prev: Callback for previous button click.
            on_cur: Callback for current button click.
            on_next: Callback for next button click.
        """
        self._prev_btn.clicked.connect(on_prev)
        self._cur_btn.clicked.connect(on_cur)
        self._next_btn.clicked.connect(on_next)
    
    def update_display(
        self,
        prev_date: Optional[datetime],
        cur_date: datetime,
        next_date: Optional[datetime],
        seen_indices: set,
        current_index: int,
    ) -> None:
        """Update the timeline display with dates and seen indicators.
        
        Args:
            prev_date: Date of previous media item, or None if not available.
            cur_date: Date of current media item.
            next_date: Date of next media item, or None if not available.
            seen_indices: Set of indices that have been viewed.
            current_index: Index of the current item.
        """
        def fmt(d: Optional[datetime]) -> str:
            if not d:
                return ''
            return f"{d.day:02d} {d.strftime('%b')} {d.year}"
        
        prev_text = fmt(prev_date)
        cur_text = fmt(cur_date)
        next_text = fmt(next_date)
        
        # Append eye indicator for seen items
        if current_index - 1 >= 0 and (current_index - 1) in seen_indices:
            prev_text += ' 👁️'
        if current_index in seen_indices:
            cur_text += ' 👁️'
        if current_index + 1 < 1000 and (current_index + 1) in seen_indices:  # arbitrary large number
            next_text += ' 👁️'
        
        # Font sizing relative to timeline height
        font_size = max(14, int(self._timeline.height() * 0.28))
        f = QtGui.QFont()
        f.setPointSize(font_size)
        f.setBold(True)
        
        for lbl in (self._prev_btn, self._cur_btn, self._next_btn):
            lbl.setFont(f)
        
        # Style: current is full white, others slightly transparent
        dim_style = 'color: rgba(255,255,255,0.6); background: transparent;'
        cur_style = 'color: rgba(255,255,255,1.0); background: transparent;'
        
        self._prev_btn.setStyleSheet(dim_style)
        self._cur_btn.setStyleSheet(cur_style)
        self._next_btn.setStyleSheet(dim_style)
        
        self._prev_btn.setText(prev_text)
        self._cur_btn.setText(cur_text)
        self._next_btn.setText(next_text)
    
    def show(self) -> None:
        """Display the timeline."""
        self._timeline.show()
    
    def hide(self) -> None:
        """Hide the timeline."""
        try:
            self._timeline.hide()
        except Exception:
            pass
    
    def is_visible(self) -> bool:
        """Check if the timeline is currently visible."""
        return self._timeline.isVisible()
    
    def get_widget(self) -> QtWidgets.QWidget:
        """Return the underlying widget."""
        return self._timeline

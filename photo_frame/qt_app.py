"""Main photo frame application window.

Orchestrates media display, user input, and UI components.
"""
import sys
import os
from datetime import datetime

from PyQt6 import QtWidgets, QtCore
from PyQt6.QtMultimediaWidgets import QVideoWidget

from photo_frame.image_finder import get_all_images_with_dates, find_closest_index
from photo_frame.input_handler import DateInputParser
from photo_frame.overlay_widget import OverlayWidget
from photo_frame.timeline_widget import TimelineWidget
from photo_frame.seen_tracker import SeenTracker, EyeIndicator
from photo_frame.media_player_wrapper import MediaPlayerWrapper
from photo_frame.media_display import MediaDisplay


class PhotoFrameQtApp(QtWidgets.QMainWindow):
    """Main photo frame application window.
    
    Orchestrates media display, input handling, and UI components to create
    an interactive fullscreen photo/video browser.
    """
    
    def __init__(self, folder):
        """Initialize the photo frame application.
        
        Args:
            folder: Path to the folder containing media files.
        """
        super().__init__()
        self.folder = folder
        self.setWindowTitle("Photo Frame (Qt)")
        self.showFullScreen()
        
        # Load media
        self.images = get_all_images_with_dates(self.folder)
        self.current_index = 0 if self.images else None
        
        # Core components
        self._seen_tracker = SeenTracker()
        self._input_parser = DateInputParser()
        
        # UI setup
        self._setup_ui()
        
        # Show initial media
        if self.current_index is not None:
            self.show_image_at_index(self.current_index)
    
    def _setup_ui(self):
        """Set up all UI components."""
        # Stacked widget: image/video switching
        self._stack = QtWidgets.QStackedWidget()
        self.setCentralWidget(self._stack)
        
        # Image display
        self._image_label = QtWidgets.QLabel()
        self._image_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self._image_label.setStyleSheet('background-color: black;')
        self._stack.addWidget(self._image_label)
        
        # Video display
        self._video_widget = QVideoWidget()
        self._video_widget.setStyleSheet('background-color: black;')
        self._stack.addWidget(self._video_widget)
        
        # Media player
        self._media_player = MediaPlayerWrapper(self._video_widget)
        self._media_player.connect_media_status_changed(self._on_media_status_changed)
        
        # Media display
        self._media_display = MediaDisplay(
            self._image_label, self._stack, self._video_widget, self._media_player
        )
        
        # Overlay for input/confirmation
        self._overlay = OverlayWidget(self)
        
        # Timers
        self._confirm_timer = QtCore.QTimer(self)
        self._confirm_timer.setSingleShot(True)
        self._confirm_timer.timeout.connect(self._confirm_show_candidate)
        
        self._clear_timer = QtCore.QTimer(self)
        self._clear_timer.setSingleShot(True)
        self._clear_timer.timeout.connect(self._clear_input)
        
        # Timeline (bottom navigation)
        self._timeline = TimelineWidget(self)
        self._timeline.connect_clicks(
            on_prev=lambda: self._on_timeline_click(self.current_index - 1),
            on_cur=lambda: self._on_timeline_click(self.current_index),
            on_next=lambda: self._on_timeline_click(self.current_index + 1),
        )
        
        # Eye indicator (top-right "seen" status)
        self._eye_indicator = EyeIndicator(self)
        try:
            self._draw_eye_indicator()
        except Exception:
            pass

    def resizeEvent(self, event):
        """Handle window resize: reposition all overlay components."""
        super().resizeEvent(event)
        try:
            self._overlay.update_position(self.width(), self.height())
            self._timeline.update_position(self.width(), self.height())
            self._eye_indicator.update_position(self.width(), self.height())
        except Exception:
            pass

    def keyPressEvent(self, event):
        """Handle keyboard input: navigation, timeline toggle, and date entry."""
        key = event.key()
        ch = event.text()
        
        # Navigation shortcuts
        if key == QtCore.Qt.Key.Key_Escape:
            self.close()
            return
        if key == QtCore.Qt.Key.Key_Left:
            self.show_prev()
            return
        if key == QtCore.Qt.Key.Key_Right:
            self.show_next()
            return
        
        # Timeline toggle
        if key == QtCore.Qt.Key.Key_T:
            if self._timeline.is_visible():
                self._timeline.hide()
            else:
                self._show_timeline()
            return
        
        # Backspace: edit input or clear it
        if key == QtCore.Qt.Key.Key_Backspace:
            if self._confirm_timer.isActive():
                self._confirm_timer.stop()
            self._input_parser.backspace()
            if not self._input_parser.get_input():
                self._clear_input()
            else:
                self._show_input_overlay()
                self._reset_clear_timer()
            return
        
        # Date input: digits and slash only
        if self._input_parser.add_char(ch):
            # Cancel pending confirmation
            if self._confirm_timer.isActive():
                self._confirm_timer.stop()
            
            self._show_input_overlay()
            self._reset_clear_timer()
            
            # If date is complete, show confirmation and schedule switch
            if self._input_parser.is_complete():
                target_date = self._input_parser.parse_to_datetime()
                if target_date:
                    idx_cand = find_closest_index(self.images, target_date)
                    if idx_cand is not None:
                        cand_date = self.images[idx_cand][1]
                        self._overlay.show_confirmation(cand_date, self.width(), self.height())
                        self._candidate_index = idx_cand
                        self._confirm_timer.start(1000)


    def _reset_clear_timer(self):
        """Start the 10-second timer to clear input."""
        self._clear_timer.start(10000)
    
    def _clear_input(self):
        """Clear the input buffer and hide all overlays."""
        self._input_parser.clear()
        self._overlay.hide()
        if self._confirm_timer.isActive():
            self._confirm_timer.stop()
    
    def _show_input_overlay(self):
        """Display the current input with a darkened background."""
        self._timeline.hide()
        self._overlay.show_input(
            self._input_parser.get_input(),
            self.width(),
            self.height()
        )

    def _show_timeline(self):
        """Show the timeline with current/prev/next media dates."""
        if not self.images or self.current_index is None:
            return
        
        idx = self.current_index
        prev_d = self.images[idx - 1][1] if idx - 1 >= 0 else None
        cur_d = self.images[idx][1]
        next_d = self.images[idx + 1][1] if idx + 1 < len(self.images) else None
        
        self._timeline.update_display(
            prev_d, cur_d, next_d,
            self._seen_tracker.seen,
            idx
        )
        self._timeline.show()
        
        try:
            self._draw_eye_indicator()
        except Exception:
            pass

    def _on_timeline_click(self, index):
        """Handle a timeline button click."""
        if index is None or index < 0 or index >= len(self.images):
            return
        
        self._mark_seen_on_leave(index)
        self.current_index = index
        self.show_image_at_index(index)
        self._timeline.hide()

    def mousePressEvent(self, event):
        """Toggle timeline on click/tap."""
        y = event.position().y()
        zone_top = self.height() - self._timeline.get_widget().height()
        
        if self._timeline.is_visible():
            if y < zone_top:
                self._timeline.hide()
        else:
            self._show_timeline()

    def _confirm_show_candidate(self):
        """Confirm and switch to the candidate index after 1s delay."""
        try:
            idx = getattr(self, '_candidate_index', None)
            if idx is not None:
                self._mark_seen_on_leave(idx)
                self.current_index = idx
                self.show_image_at_index(idx)
        except Exception:
            pass
        finally:
            self._clear_input()

    def show_image_at_index(self, idx):
        """Load and display media at the given index."""
        if idx is None or idx < 0 or idx >= len(self.images):
            return
        
        # Hide eye initially; will show if already seen
        self._eye_indicator.hide()
        
        path, _ = self.images[idx]
        self._media_display.show_media(path)
        
        try:
            self._draw_eye_indicator()
        except Exception:
            pass

    def show_prev(self):
        """Navigate to the previous media item."""
        if self.current_index is None:
            return
        new_index = max(0, self.current_index - 1)
        self._mark_seen_on_leave(new_index)
        self.current_index = new_index
        self.show_image_at_index(self.current_index)
    
    def show_next(self):
        """Navigate to the next media item."""
        if self.current_index is None:
            return
        new_index = min(len(self.images) - 1, self.current_index + 1)
        self._mark_seen_on_leave(new_index)
        self.current_index = new_index
        self.show_image_at_index(self.current_index)

    def _on_media_status_changed(self, status):
        """Mark media as seen when playback ends."""
        from PyQt6.QtMultimedia import QMediaPlayer
        try:
            if status == QMediaPlayer.MediaStatus.EndOfMedia:
                if self.current_index is not None:
                    self._seen_tracker.mark_seen(self.current_index)
                self._media_player.stop()
                # Show poster image
                if self.current_index is not None:
                    self.show_image_at_index(self.current_index)
        except Exception:
            pass
    
    def _mark_seen_on_leave(self, new_index):
        """Mark current index as seen when navigating away."""
        if getattr(self, 'current_index', None) is None or new_index is None:
            return
        if self.current_index == new_index:
            return
        
        self._seen_tracker.mark_seen(self.current_index)
        try:
            self._draw_eye_indicator()
        except Exception:
            pass
    
    def _draw_eye_indicator(self):
        """Show eye indicator if current media has been seen."""
        if getattr(self, 'current_index', None) is None:
            self._eye_indicator.hide()
            return
        is_seen = self._seen_tracker.is_seen(self.current_index)
        self._eye_indicator.show_if_seen(is_seen)


def main():
    app = QtWidgets.QApplication([])
    win = PhotoFrameQtApp("media")
    win.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()

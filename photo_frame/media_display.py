"""Media display logic for images and videos.

Handles scaling, rendering, and format-specific display.
"""
import os
from PyQt6 import QtGui, QtCore, QtWidgets
from PyQt6.QtMultimediaWidgets import QVideoWidget

from photo_frame.media_utils import VIDEO_EXTS
from photo_frame.media_player_wrapper import MediaPlayerWrapper


class MediaDisplay:
    """Manages display of images and videos to appropriate widgets.
    
    Single responsibility: handle the logic for choosing which widget to use
    and loading/scaling media appropriately.
    """
    
    def __init__(
        self, image_label: QtWidgets.QLabel, 
        stacked_widget: QtWidgets.QStackedWidget,
        video_widget: QVideoWidget,
        media_player: MediaPlayerWrapper
    ):
        """Initialize the media display with target widgets.
        
        Args:
            image_label: QLabel for displaying images.
            stacked_widget: QStackedWidget to switch between image/video modes.
            video_widget: QVideoWidget for video playback.
            media_player: MediaPlayerWrapper for controlling playback.
        """
        self._image_label = image_label
        self._stacked = stacked_widget
        self._video_widget = video_widget
        self._media_player = media_player
    
    def show_media(self, file_path: str) -> None:
        """Load and display media (image or video).
        
        Automatically determines whether to show as image or video based on
        file extension. Videos are played; images are scaled and displayed.
        
        Args:
            file_path: Absolute path to the media file.
        """
        # Stop any playing video first
        self._media_player.stop()
        
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext in VIDEO_EXTS:
            self._display_video(file_path)
        else:
            self._display_image(file_path)
    
    def _display_image(self, file_path: str) -> None:
        """Display an image file scaled to fit the window.
        
        Args:
            file_path: Path to the image file.
        """
        self._stacked.setCurrentWidget(self._image_label)
        pix = QtGui.QPixmap(file_path)
        if not pix.isNull():
            scaled = pix.scaled(
                self._stacked.width(),
                self._stacked.height(),
                QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                QtCore.Qt.TransformationMode.SmoothTransformation
            )
            self._image_label.setPixmap(scaled)
    
    def _display_video(self, file_path: str) -> None:
        """Display and play a video file.
        
        Sets focus policies to ensure keyboard events are handled by the main window.
        
        Args:
            file_path: Path to the video file.
        """
        self._stacked.setCurrentWidget(self._video_widget)
        self._media_player.play_video(file_path)
        
        try:
            # Ensure video widget doesn't capture focus
            self._video_widget.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
            # Raise timeline above video if visible
            self._video_widget.raise_()
        except Exception:
            pass

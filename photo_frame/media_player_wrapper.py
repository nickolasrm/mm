"""Media player wrapper for audio/video playback.

Encapsulates QMediaPlayer and QAudioOutput with a simple control interface.
"""
import os
from PyQt6.QtCore import QUrl
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QVideoWidget
from PyQt6 import QtCore


class MediaPlayerWrapper:
    """Wraps QMediaPlayer and QAudioOutput for simplified control.
    
    Handles video setup, playback, and state management in one place.
    """
    
    def __init__(self, video_widget: QVideoWidget):
        """Initialize the media player with a video output widget.
        
        Args:
            video_widget: A QVideoWidget to display video content.
        """
        self._audio = QAudioOutput()
        self._player = QMediaPlayer()
        self._player.setAudioOutput(self._audio)
        self._player.setVideoOutput(video_widget)
        
        # Mute audio by default
        self._audio.setVolume(0.0)
    
    def connect_media_status_changed(self, callback) -> None:
        """Connect a callback to media status changes.
        
        Args:
            callback: A callable that takes a QMediaPlayer.MediaStatus.
        """
        self._player.mediaStatusChanged.connect(callback)
    
    def play_video(self, file_path: str) -> None:
        """Load and play a video file.
        
        Args:
            file_path: Absolute path to the video file.
        """
        self.stop()
        url = QUrl.fromLocalFile(os.path.abspath(file_path))
        self._player.setSource(url)
        self._player.play()
    
    def stop(self) -> None:
        """Stop playback if currently playing."""
        try:
            if self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
                self._player.stop()
        except Exception:
            pass
    
    def is_playing(self) -> bool:
        """Check if media is currently playing.
        
        Returns:
            True if playback is active, False otherwise.
        """
        try:
            return self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState
        except Exception:
            return False
    
    def get_player(self) -> QMediaPlayer:
        """Return the underlying QMediaPlayer instance."""
        return self._player

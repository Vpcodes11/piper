import React from 'react';

function AudioPlayer({ audioUrl, audioRef }) {
  return (
    <div className="audio-player">
      <audio
        ref={audioRef}
        className="audio-element"
        controls
        src={audioUrl}
      >
        Your browser does not support the audio element.
      </audio>
    </div>
  );
}

export default AudioPlayer;

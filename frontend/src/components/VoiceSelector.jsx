import React from "react";

function VoiceSelector({ voices, selectedVoice, onVoiceChange, disabled }) {
  return (
    <select
      className="voice-select"
      value={selectedVoice}
      onChange={onVoiceChange}
      disabled={disabled}
    >
      {voices.length === 0 ? (
        <option value="">No voices available</option>
      ) : (
        <>
          <option value="">-- Select a voice --</option>
          {voices.map((voice) => (
            <option key={voice.name} value={voice.name}>
              {voice.displayName}
            </option>
          ))}
        </>
      )}
    </select>
  );
}

export default VoiceSelector;

import React from "react";

function StatusIndicator({ status, errorMessage, engine }) {
  const getStatusMessage = () => {
    const engineLabel = engine === "xtts" ? "XTTS v2" : "Piper";
    
    switch (status) {
      case "ready":
        return `Ready to generate speech (${engineLabel})`;
      case "generating":
        return `Generating speech with ${engineLabel}...`;
      case "complete":
        return "Speech generated successfully!";
      case "error":
        return "An error occurred";
      default:
        return "Unknown status";
    }
  };

  return (
    <div>
      <div className={`status-indicator ${status}`}>
        <span className="status-dot"></span>
        <span>{getStatusMessage()}</span>
      </div>
      {errorMessage && <div className="error-message">{errorMessage}</div>}
    </div>
  );
}

export default StatusIndicator;

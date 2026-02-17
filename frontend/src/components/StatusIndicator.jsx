import React from "react";

function StatusIndicator({ status, errorMessage }) {
  const getStatusMessage = () => {
    switch (status) {
      case "ready":
        return "Ready to generate speech";
      case "generating":
        return "Generating speech...";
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

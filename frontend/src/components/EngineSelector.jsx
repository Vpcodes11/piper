import React, { useEffect, useState } from "react";
import "./EngineSelector.css";

function EngineSelector({ selectedEngine, onEngineChange, disabled, engines }) {
  return (
    <div className="engine-selector-container">
      <label className="engine-label">Speech Engine</label>
      <div className="engine-options">
        {engines &&
          engines.map((engine) => (
            <div key={engine.name} className="engine-option">
              <input
                type="radio"
                id={`engine-${engine.name}`}
                name="engine"
                value={engine.name}
                checked={selectedEngine === engine.name}
                onChange={onEngineChange}
                disabled={disabled || !engine.available}
                className="engine-radio"
              />
              <label
                htmlFor={`engine-${engine.name}`}
                className="engine-label-text"
              >
                <span className="engine-name">{engine.name}</span>
                <span className="engine-desc">{engine.characteristics}</span>
                {!engine.available && (
                  <span className="engine-unavailable">
                    (Requires Python 3.9-3.11)
                  </span>
                )}
              </label>
            </div>
          ))}
      </div>
    </div>
  );
}

export default EngineSelector;

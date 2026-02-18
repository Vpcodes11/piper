import React, { useState, useEffect, useRef } from "react";
import axios from "axios";
import EngineSelector from "./components/EngineSelector";
import VoiceSelector from "./components/VoiceSelector";
import TextInput from "./components/TextInput";
import AudioPlayer from "./components/AudioPlayer";
import StatusIndicator from "./components/StatusIndicator";
import "./App.css";

const API_BASE_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000";

function App() {
  // Engine and voices state
  const [engines, setEngines] = useState([]);
  const [selectedEngine, setSelectedEngine] = useState("piper");
  const [voices, setVoices] = useState([]);
  const [selectedVoice, setSelectedVoice] = useState("");

  // Generation state
  const [text, setText] = useState("");
  const [status, setStatus] = useState("ready");
  const [errorMessage, setErrorMessage] = useState("");
  const [audioUrl, setAudioUrl] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const audioRef = useRef(null);

  // Fetch available engines on mount
  useEffect(() => {
    const fetchEngines = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/engines`);
        setEngines(response.data.engines);
        setStatus("ready");
        setErrorMessage("");
      } catch (error) {
        console.error("Error fetching engines:", error);
        setErrorMessage("Failed to load speech engines.");
        setStatus("error");
      }
    };

    fetchEngines();
  }, []);

  // Fetch voices when engine changes
  useEffect(() => {
    const fetchVoices = async () => {
      try {
        setIsLoading(true);
        const response = await axios.get(
          `${API_BASE_URL}/voices?engine=${selectedEngine}`,
        );
        const voiceList = response.data.voices;
        setVoices(voiceList);

        // Auto-select first voice if available
        if (voiceList.length > 0) {
          setSelectedVoice(voiceList[0].name);
        }

        setStatus("ready");
        setErrorMessage("");
      } catch (error) {
        console.error(`Error fetching ${selectedEngine} voices:`, error);
        setErrorMessage(`Failed to load ${selectedEngine} voice models.`);
        setStatus("error");
        setVoices([]);
      } finally {
        setIsLoading(false);
      }
    };

    fetchVoices();
  }, [selectedEngine]);

  // Handle text input change
  const handleTextChange = (e) => {
    setText(e.target.value);
  };

  // Handle engine change
  const handleEngineChange = (e) => {
    setSelectedEngine(e.target.value);
    setText(""); // Clear text when changing engines
    setAudioUrl(""); // Clear audio
  };

  // Handle voice selection
  const handleVoiceChange = (e) => {
    setSelectedVoice(e.target.value);
  };

  // Generate speech
  const handleGenerate = async () => {
    if (!text.trim()) {
      setErrorMessage("Please enter some text");
      setStatus("error");
      return;
    }

    if (!selectedVoice) {
      setErrorMessage("Please select a voice");
      setStatus("error");
      return;
    }

    try {
      setStatus("generating");
      setErrorMessage("");
      setAudioUrl("");

      const payload = {
        text: text.trim(),
        engine: selectedEngine,
        voice: selectedVoice,
        language: selectedEngine === "xtts" ? "en" : undefined,
      };

      const response = await axios.post(`${API_BASE_URL}/generate`, payload);

      if (response.data.status === "success") {
        // Set audio URL to trigger playback
        setAudioUrl(`${API_BASE_URL}/audio?t=${Date.now()}`);
        setStatus("complete");

        // Auto-play the audio
        if (audioRef.current) {
          setTimeout(() => {
            audioRef.current?.play();
          }, 100);
        }
      }
    } catch (error) {
      console.error("Error generating speech:", error);
      const errorMsg =
        error.response?.data?.detail ||
        error.message ||
        "Failed to generate speech";
      setErrorMessage(errorMsg);
      setStatus("error");
    }
  };

  // Handle key press (Ctrl+Enter to generate)
  const handleKeyPress = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      handleGenerate();
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>Speech Synthesis</h1>
        <p className="subtitle">Unified TTS with Piper & XTTS v2</p>
      </header>

      <main className="app-main">
        {isLoading && engines.length === 0 ? (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Loading speech engines...</p>
          </div>
        ) : (
          <div className="content-wrapper">
            <div className="left-panel">
              {/* Engine Selector */}
              <section className="section">
                <EngineSelector
                  selectedEngine={selectedEngine}
                  onEngineChange={handleEngineChange}
                  disabled={status === "generating"}
                  engines={engines}
                />
              </section>

              {/* Voice Selector */}
              <section className="section">
                <h2>Select Voice</h2>
                {isLoading ? (
                  <div className="loading-spinner">Loading voices...</div>
                ) : (
                  <VoiceSelector
                    voices={voices}
                    selectedVoice={selectedVoice}
                    onVoiceChange={handleVoiceChange}
                    disabled={status === "generating" || voices.length === 0}
                  />
                )}
              </section>

              {/* Text Input */}
              <section className="section">
                <h2>Enter Text</h2>
                <TextInput
                  value={text}
                  onChange={handleTextChange}
                  onKeyPress={handleKeyPress}
                  disabled={status === "generating"}
                  placeholder="Type your text here... (Ctrl+Enter to generate)"
                />
              </section>

              {/* Generate button */}
              <section className="section button-section">
                <button
                  className={`generate-button ${status === "generating" ? "loading" : ""}`}
                  onClick={handleGenerate}
                  disabled={status === "generating" || voices.length === 0}
                >
                  {status === "generating" ? (
                    <>
                      <span className="spinner-small"></span>
                      Generating...
                    </>
                  ) : (
                    "Generate Speech"
                  )}
                </button>
              </section>
            </div>

            <div className="right-panel">
              {/* Status Indicator */}
              <section className="section">
                <h2>Status</h2>
                <StatusIndicator
                  status={status}
                  errorMessage={errorMessage}
                  engine={selectedEngine}
                />
              </section>

              {/* Audio Player */}
              {audioUrl && (
                <section className="section">
                  <h2>Audio Player</h2>
                  <AudioPlayer audioUrl={audioUrl} audioRef={audioRef} />
                </section>
              )}

              {/* Info/Tips */}
              <section className="section info-section">
                <h3>How to Use</h3>
                <ul className="tips-list">
                  <li>
                    <strong>Piper:</strong> ⚡ Fast, lightweight synthesis
                  </li>
                  <li>
                    <strong>XTTS:</strong> 🎭 High-quality, human-like speech
                  </li>
                  <li>
                    Press <kbd>Ctrl+Enter</kbd> to quickly generate
                  </li>
                  <li>
                    Audio is saved to <code>C:\piper\output\speech.wav</code>
                  </li>
                </ul>
              </section>

              {/* Engine Info */}
              <section className="section info-section">
                <h3>Engine Details</h3>
                <div className="engine-details">
                  {engines.map((engine) => (
                    <div
                      key={engine.name}
                      className={`engine-info ${!engine.available ? "unavailable" : ""}`}
                    >
                      <strong>{engine.name}</strong>
                      <p>{engine.description}</p>
                      <small>Time: {engine.generation_time}</small>
                    </div>
                  ))}
                </div>
              </section>
            </div>
          </div>
        )}
      </main>

      <footer className="app-footer">
        <p>Speech Synthesis v2.0 • Running on http://localhost:3000</p>
      </footer>
    </div>
  );
}

export default App;

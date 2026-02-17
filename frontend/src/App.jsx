import React, { useState, useEffect, useRef } from "react";
import axios from "axios";
import VoiceSelector from "./components/VoiceSelector";
import TextInput from "./components/TextInput";
import AudioPlayer from "./components/AudioPlayer";
import StatusIndicator from "./components/StatusIndicator";
import "./App.css";

const API_BASE_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000";

function App() {
  const [voices, setVoices] = useState([]);
  const [selectedVoice, setSelectedVoice] = useState("");
  const [text, setText] = useState("");
  const [status, setStatus] = useState("ready"); // ready, generating, complete, error
  const [errorMessage, setErrorMessage] = useState("");
  const [audioUrl, setAudioUrl] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const audioRef = useRef(null);

  // Fetch available voices on component mount
  useEffect(() => {
    const fetchVoices = async () => {
      try {
        setIsLoading(true);
        const response = await axios.get(`${API_BASE_URL}/voices`);
        const voiceList = response.data.voices;
        setVoices(voiceList);

        // Auto-select first voice if available
        if (voiceList.length > 0) {
          setSelectedVoice(voiceList[0].name);
        }

        setStatus("ready");
        setErrorMessage("");
      } catch (error) {
        console.error("Error fetching voices:", error);
        setErrorMessage(
          "Failed to load voice models. Make sure the backend is running.",
        );
        setStatus("error");
      } finally {
        setIsLoading(false);
      }
    };

    fetchVoices();
  }, []);

  // Handle text input change
  const handleTextChange = (e) => {
    setText(e.target.value);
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

      const response = await axios.post(`${API_BASE_URL}/generate`, {
        text: text.trim(),
        voice: selectedVoice,
      });

      if (response.data.status === "success") {
        // Set audio URL to trigger playback
        setAudioUrl(`${API_BASE_URL}/audio?t=${Date.now()}`); // Add timestamp to avoid cache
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
        <h1>Piper TTS</h1>
        <p className="subtitle">Local Text-to-Speech Synthesis</p>
      </header>

      <main className="app-main">
        {isLoading ? (
          <div className="loading-container">
            <div className="spinner"></div>
            <p>Loading voice models...</p>
          </div>
        ) : (
          <div className="content-wrapper">
            <div className="left-panel">
              <section className="section">
                <h2>Select Voice</h2>
                <VoiceSelector
                  voices={voices}
                  selectedVoice={selectedVoice}
                  onVoiceChange={handleVoiceChange}
                  disabled={status === "generating"}
                />
              </section>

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
              <section className="section">
                <h2>Status</h2>
                <StatusIndicator status={status} errorMessage={errorMessage} />
              </section>

              {audioUrl && (
                <section className="section">
                  <h2>Audio Player</h2>
                  <AudioPlayer audioUrl={audioUrl} audioRef={audioRef} />
                </section>
              )}

              <section className="section info-section">
                <h3>Tips</h3>
                <ul className="tips-list">
                  <li>
                    Press <kbd>Ctrl+Enter</kbd> to quickly generate speech
                  </li>
                  <li>
                    Generated audio is saved to{" "}
                    <code>C:\piper\output\speech.wav</code>
                  </li>
                  <li>
                    Voice models are loaded from <code>C:\piper\voices\</code>
                  </li>
                  <li>Each generation overwrites the previous audio</li>
                </ul>
              </section>
            </div>
          </div>
        )}
      </main>

      <footer className="app-footer">
        <p>Piper TTS Frontend • Running on http://localhost:3000</p>
      </footer>
    </div>
  );
}

export default App;

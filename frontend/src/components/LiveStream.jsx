import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';

const LiveStream = () => {
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamData, setStreamData] = useState(null);
  const [error, setError] = useState(null);
  const [connectionStatus, setConnectionStatus] = useState('disconnected');
  const [currentMode, setCurrentMode] = useState('threat');
  const wsRef = useRef(null);
  const imgRef = useRef(null);

  useEffect(() => {
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  const connectWebSocket = () => {
    try {
      const wsUrl = `ws://localhost:8000/ws`;
      wsRef.current = new WebSocket(wsUrl);

      wsRef.current.onopen = () => {
        console.log('WebSocket connected');
        setConnectionStatus('connected');
        setError(null);
      };

      wsRef.current.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          
          if (data.type === 'frame') {
            setStreamData(data);
            if (imgRef.current) {
              imgRef.current.src = `data:image/jpeg;base64,${data.data}`;
            }
          } else if (data.type === 'error') {
            setError(data.message);
          } else if (data.type === 'mode_switched') {
            setCurrentMode(data.mode);
          }
        } catch (err) {
          console.error('Error parsing WebSocket message:', err);
        }
      };

      wsRef.current.onclose = () => {
        console.log('WebSocket disconnected');
        setConnectionStatus('disconnected');
        setIsStreaming(false);
      };

      wsRef.current.onerror = (error) => {
        console.error('WebSocket error:', error);
        setError('WebSocket connection failed');
        setConnectionStatus('error');
      };
    } catch (err) {
      setError('Failed to connect to WebSocket');
      setConnectionStatus('error');
    }
  };

  const startStream = async () => {
    try {
      // Start detection on backend
      await axios.post('/start');
      
      // Connect WebSocket if not connected
      if (!wsRef.current || wsRef.current.readyState === WebSocket.CLOSED) {
        connectWebSocket();
      }
      
      // Wait for connection
      setTimeout(() => {
        if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
          wsRef.current.send(JSON.stringify({ type: 'start_stream' }));
          setIsStreaming(true);
          setError(null);
        }
      }, 1000);
    } catch (err) {
      setError('Failed to start stream: ' + err.message);
    }
  };

  const stopStream = async () => {
    try {
      // Stop detection on backend
      await axios.post('/stop');
      
      // Stop WebSocket stream
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'stop_stream' }));
      }
      
      setIsStreaming(false);
      setStreamData(null);
    } catch (err) {
      setError('Failed to stop stream: ' + err.message);
    }
  };

  const switchMode = async () => {
    try {
      const response = await axios.post('/switch-mode');
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'switch_mode' }));
      }
    } catch (err) {
      setError('Failed to switch mode: ' + err.message);
    }
  };

  const getThreatLevelClass = (level) => {
    switch (level?.toLowerCase()) {
      case 'safe': return 'threat-safe';
      case 'medium': return 'threat-medium';
      case 'high': return 'threat-high';
      case 'critical': return 'threat-critical';
      default: return 'threat-safe';
    }
  };

  const getConnectionStatusColor = () => {
    switch (connectionStatus) {
      case 'connected': return '#28a745';
      case 'disconnected': return '#6c757d';
      case 'error': return '#dc3545';
      default: return '#6c757d';
    }
  };

  return (
    <div className="card">
      <div className="live-stream-container">
        {isStreaming && streamData ? (
          <img
            ref={imgRef}
            className="live-stream-video"
            alt="Live Stream"
            onError={() => setError('Failed to load video frame')}
          />
        ) : (
          <div className="stream-overlay">
            {error ? (
              <div>
                <div style={{ fontSize: '3rem', marginBottom: '20px' }}>⚠️</div>
                <div>Error: {error}</div>
                <button 
                  className="btn btn-primary" 
                  onClick={startStream}
                  style={{ marginTop: '20px' }}
                >
                  Retry Connection
                </button>
              </div>
            ) : (
              <div>
                <div style={{ fontSize: '3rem', marginBottom: '20px' }}>📹</div>
                <div>Click "Start Stream" to begin live detection</div>
              </div>
            )}
          </div>
        )}
        
        <div className="stream-controls">
          <div className="stream-status">
            <span 
              className="status-indicator" 
              style={{ backgroundColor: getConnectionStatusColor() }}
            ></span>
            {connectionStatus.toUpperCase()} | {currentMode.toUpperCase()} MODE
            {streamData?.metadata?.camera_source && (
              <span> | {streamData.metadata.camera_source}</span>
            )}
          </div>
          
          {streamData?.metadata?.threat_level && (
            <div className={`threat-level-indicator ${getThreatLevelClass(streamData.metadata.threat_level)}`}>
              {streamData.metadata.threat_level}
            </div>
          )}
        </div>
      </div>
      
      <div style={{ marginTop: '20px', textAlign: 'center' }}>
        <button 
          className={`btn ${isStreaming ? 'btn-danger' : 'btn-success'}`}
          onClick={isStreaming ? stopStream : startStream}
          disabled={connectionStatus === 'error'}
        >
          {isStreaming ? '⏹️ Stop Stream' : '▶️ Start Stream'}
        </button>
        
        <button 
          className="btn btn-secondary"
          onClick={switchMode}
          disabled={!isStreaming}
        >
          🔄 Switch to {currentMode === 'threat' ? 'Gesture' : 'Threat'} Mode
        </button>
        
        {connectionStatus === 'disconnected' && !isStreaming && (
          <button 
            className="btn btn-primary"
            onClick={connectWebSocket}
          >
            🔌 Connect
          </button>
        )}
      </div>
      
      {error && (
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>
      )}
    </div>
  );
};

export default LiveStream;
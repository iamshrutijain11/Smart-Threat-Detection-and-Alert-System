import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Profile = () => {
  const [modelInfo, setModelInfo] = useState(null);
  const [availableModels, setAvailableModels] = useState([]);
  const [systemStatus, setSystemStatus] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);

  useEffect(() => {
    fetchModelInfo();
    fetchAvailableModels();
    fetchSystemStatus();
  }, []);

  const fetchModelInfo = async () => {
    try {
      const response = await axios.get('/model');
      setModelInfo(response.data);
    } catch (error) {
      console.error('Failed to fetch model info:', error);
    }
  };

  const fetchAvailableModels = async () => {
    try {
      const response = await axios.get('/model/list');
      setAvailableModels(response.data.models || []);
    } catch (error) {
      console.error('Failed to fetch available models:', error);
    }
  };

  const fetchSystemStatus = async () => {
    try {
      const response = await axios.get('/status');
      setSystemStatus(response.data);
    } catch (error) {
      console.error('Failed to fetch system status:', error);
    }
  };

  const switchModel = async (modelPath) => {
    setLoading(true);
    setMessage(null);
    
    try {
      await axios.post('/model/switch', null, {
        params: { model_path: modelPath }
      });
      
      setMessage({ type: 'success', text: `Successfully switched to ${modelPath}` });
      await fetchModelInfo();
      await fetchSystemStatus();
    } catch (error) {
      setMessage({ 
        type: 'error', 
        text: `Failed to switch model: ${error.response?.data?.detail || error.message}` 
      });
    } finally {
      setLoading(false);
    }
  };

  const refreshData = async () => {
    setLoading(true);
    await Promise.all([
      fetchModelInfo(),
      fetchAvailableModels(),
      fetchSystemStatus()
    ]);
    setLoading(false);
    setMessage({ type: 'success', text: 'Data refreshed successfully' });
  };

  return (
    <div className="container">
      <div className="page-header">
        <h1>👤 System Profile & Settings</h1>
        <p>Manage your AI model configuration and system settings</p>
      </div>

      {message && (
        <div className={message.type === 'error' ? 'error-message' : 'success-message'}>
          {message.text}
        </div>
      )}

      <div className="grid grid-2">
        {/* Current Model Information */}
        <div className="card">
          <h3 style={{ marginBottom: '20px', color: '#333' }}>
            🤖 Current AI Model
          </h3>
          
          {modelInfo ? (
            <div>
              <div style={{ marginBottom: '15px' }}>
                <strong>Model Path:</strong>
                <div style={{ 
                  color: '#666', 
                  fontFamily: 'monospace', 
                  backgroundColor: '#f8f9fa',
                  padding: '8px',
                  borderRadius: '5px',
                  marginTop: '5px',
                  wordBreak: 'break-all'
                }}>
                  {modelInfo.model_path || 'Unknown'}
                </div>
              </div>

              <div style={{ marginBottom: '15px' }}>
                <strong>Supported Classes:</strong>
                <div style={{ marginTop: '10px' }}>
                  {modelInfo.names ? (
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '5px' }}>
                      {Object.entries(modelInfo.names).map(([id, name]) => (
                        <span 
                          key={id}
                          style={{
                            backgroundColor: '#e9ecef',
                            padding: '4px 8px',
                            borderRadius: '12px',
                            fontSize: '0.8rem',
                            color: '#495057'
                          }}
                        >
                          {name}
                        </span>
                      ))}
                    </div>
                  ) : (
                    <div style={{ color: '#666' }}>No class information available</div>
                  )}
                </div>
              </div>

              <div style={{ marginBottom: '15px' }}>
                <strong>Total Classes:</strong>
                <div style={{ color: '#666' }}>
                  {modelInfo.names ? Object.keys(modelInfo.names).length : 'Unknown'}
                </div>
              </div>
            </div>
          ) : (
            <div style={{ textAlign: 'center', color: '#666', padding: '20px' }}>
              <div style={{ fontSize: '2rem', marginBottom: '10px' }}>🤖</div>
              <div>Loading model information...</div>
            </div>
          )}
        </div>

        {/* System Status */}
        <div className="card">
          <h3 style={{ marginBottom: '20px', color: '#333' }}>
            ⚙️ System Status
          </h3>
          
          {systemStatus ? (
            <div>
              <div className="stats-grid" style={{ gridTemplateColumns: '1fr 1fr' }}>
                <div style={{ textAlign: 'center' }}>
                  <div style={{ 
                    fontSize: '1.5rem', 
                    fontWeight: 'bold',
                    color: systemStatus.running ? '#28a745' : '#6c757d'
                  }}>
                    {systemStatus.running ? '🟢' : '🔴'}
                  </div>
                  <div style={{ fontSize: '0.9rem', color: '#666' }}>
                    {systemStatus.running ? 'Running' : 'Stopped'}
                  </div>
                </div>
                
                <div style={{ textAlign: 'center' }}>
                  <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#667eea' }}>
                    {systemStatus.mode?.toUpperCase() || 'UNKNOWN'}
                  </div>
                  <div style={{ fontSize: '0.9rem', color: '#666' }}>Mode</div>
                </div>
              </div>

              <div style={{ marginTop: '20px' }}>
                <div style={{ marginBottom: '10px' }}>
                  <strong>Camera Source:</strong>
                  <span style={{ marginLeft: '10px', color: '#666' }}>
                    {systemStatus.camera_source || 'Not connected'}
                  </span>
                </div>

                <div style={{ marginBottom: '10px' }}>
                  <strong>Camera Available:</strong>
                  <span style={{ marginLeft: '10px', color: systemStatus.camera_available ? '#28a745' : '#dc3545' }}>
                    {systemStatus.camera_available ? '✅ Yes' : '❌ No'}
                  </span>
                </div>

                <div style={{ marginBottom: '10px' }}>
                  <strong>Tracked Objects:</strong>
                  <span style={{ marginLeft: '10px', color: '#667eea' }}>
                    {systemStatus.total_tracked_objects || 0}
                  </span>
                </div>

                {systemStatus.mobile_ip && (
                  <div style={{ marginBottom: '10px' }}>
                    <strong>Mobile Camera IP:</strong>
                    <div style={{ 
                      color: '#666', 
                      fontFamily: 'monospace',
                      backgroundColor: '#f8f9fa',
                      padding: '5px',
                      borderRadius: '3px',
                      marginTop: '5px'
                    }}>
                      {systemStatus.mobile_ip}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div style={{ textAlign: 'center', color: '#666', padding: '20px' }}>
              <div style={{ fontSize: '2rem', marginBottom: '10px' }}>⚙️</div>
              <div>Loading system status...</div>
            </div>
          )}
        </div>
      </div>

      {/* Available Models */}
      <div className="card">
        <h3 style={{ marginBottom: '20px', color: '#333' }}>
          📦 Available Models
        </h3>
        
        {availableModels.length > 0 ? (
          <div>
            <p style={{ color: '#666', marginBottom: '20px' }}>
              Switch between different YOLO models for various detection capabilities.
            </p>
            
            <div style={{ display: 'grid', gap: '15px' }}>
              {availableModels.map((model, index) => (
                <div 
                  key={index}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '15px',
                    backgroundColor: '#f8f9fa',
                    borderRadius: '10px',
                    border: modelInfo?.model_path?.includes(model) ? '2px solid #667eea' : '1px solid #e9ecef'
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 'bold', marginBottom: '5px' }}>
                      {model.split('/').pop()}
                    </div>
                    <div style={{ fontSize: '0.8rem', color: '#666', fontFamily: 'monospace' }}>
                      {model}
                    </div>
                    {modelInfo?.model_path?.includes(model) && (
                      <div style={{ fontSize: '0.8rem', color: '#667eea', marginTop: '5px' }}>
                        ✅ Currently Active
                      </div>
                    )}
                  </div>
                  
                  <button
                    className={`btn ${modelInfo?.model_path?.includes(model) ? 'btn-secondary' : 'btn-primary'}`}
                    onClick={() => switchModel(model)}
                    disabled={loading || modelInfo?.model_path?.includes(model)}
                    style={{ minWidth: '100px' }}
                  >
                    {loading ? (
                      <span className="loading-spinner"></span>
                    ) : modelInfo?.model_path?.includes(model) ? (
                      'Active'
                    ) : (
                      'Switch'
                    )}
                  </button>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <div style={{ textAlign: 'center', color: '#666', padding: '40px' }}>
            <div style={{ fontSize: '3rem', marginBottom: '10px' }}>📦</div>
            <div>No models found</div>
            <div style={{ fontSize: '0.9rem', marginTop: '5px' }}>
              Make sure YOLO model files are in the models/ directory
            </div>
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="card">
        <h3 style={{ marginBottom: '20px', color: '#333' }}>
          🔧 Actions
        </h3>
        
        <div style={{ display: 'flex', gap: '15px', flexWrap: 'wrap' }}>
          <button
            className="btn btn-primary"
            onClick={refreshData}
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="loading-spinner"></span>
                Refreshing...
              </>
            ) : (
              '🔄 Refresh Data'
            )}
          </button>
          
          <button
            className="btn btn-secondary"
            onClick={() => window.location.reload()}
          >
            🔄 Reload Page
          </button>
        </div>
      </div>
    </div>
  );
};

export default Profile;
import React, { useState } from 'react';
import axios from 'axios';

const ThreatAnalysis = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  const [confidence, setConfidence] = useState(0.45);
  const [iou, setIou] = useState(0.5);

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file && file.type.startsWith('image/')) {
      setSelectedFile(file);
      setResults(null);
      setError(null);
    } else {
      setError('Please select a valid image file');
    }
  };

  const analyzeImage = async () => {
    if (!selectedFile) {
      setError('Please select an image first');
      return;
    }

    setAnalyzing(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);
      formData.append('conf', confidence);
      formData.append('iou', iou);

      const response = await axios.post('/infer', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setResults(response.data);
    } catch (err) {
      setError('Failed to analyze image: ' + (err.response?.data?.detail || err.message));
    } finally {
      setAnalyzing(false);
    }
  };

  const getThreatLevel = (detections) => {
    if (!detections || detections.length === 0) return 'SAFE';
    
    const hasWeapons = detections.some(d => ['knife', 'scissors'].includes(d.class));
    if (hasWeapons) return 'CRITICAL';
    
    const hasBags = detections.some(d => ['backpack', 'handbag', 'suitcase'].includes(d.class));
    if (hasBags) return 'MEDIUM';
    
    return 'SAFE';
  };

  const getThreatLevelClass = (level) => {
    switch (level) {
      case 'SAFE': return 'threat-safe';
      case 'MEDIUM': return 'threat-medium';
      case 'HIGH': return 'threat-high';
      case 'CRITICAL': return 'threat-critical';
      default: return 'threat-safe';
    }
  };

  return (
    <div className="container">
      <div className="page-header">
        <h1>🔍 Threat Analysis</h1>
        <p>Upload images for AI-powered threat detection analysis</p>
      </div>

      <div className="grid grid-2">
        {/* Upload Section */}
        <div className="card">
          <h3 style={{ marginBottom: '20px', color: '#333' }}>
            📤 Upload Image
          </h3>
          
          <div style={{ marginBottom: '20px' }}>
            <input
              type="file"
              accept="image/*"
              onChange={handleFileSelect}
              style={{
                width: '100%',
                padding: '10px',
                border: '2px dashed #667eea',
                borderRadius: '10px',
                backgroundColor: '#f8f9fa'
              }}
            />
          </div>

          {selectedFile && (
            <div style={{ marginBottom: '20px' }}>
              <img
                src={URL.createObjectURL(selectedFile)}
                alt="Selected"
                style={{
                  width: '100%',
                  maxHeight: '300px',
                  objectFit: 'contain',
                  borderRadius: '10px',
                  border: '1px solid #ddd'
                }}
              />
            </div>
          )}

          {/* Configuration */}
          <div style={{ marginBottom: '20px' }}>
            <h4 style={{ marginBottom: '15px', color: '#333' }}>Detection Settings</h4>
            
            <div style={{ marginBottom: '15px' }}>
              <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                Confidence Threshold: {confidence}
              </label>
              <input
                type="range"
                min="0.1"
                max="1.0"
                step="0.05"
                value={confidence}
                onChange={(e) => setConfidence(parseFloat(e.target.value))}
                style={{ width: '100%' }}
              />
            </div>

            <div style={{ marginBottom: '15px' }}>
              <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                IoU Threshold: {iou}
              </label>
              <input
                type="range"
                min="0.1"
                max="1.0"
                step="0.05"
                value={iou}
                onChange={(e) => setIou(parseFloat(e.target.value))}
                style={{ width: '100%' }}
              />
            </div>
          </div>

          <button
            className="btn btn-primary"
            onClick={analyzeImage}
            disabled={!selectedFile || analyzing}
            style={{ width: '100%' }}
          >
            {analyzing ? (
              <>
                <span className="loading-spinner"></span>
                Analyzing...
              </>
            ) : (
              '🔍 Analyze Image'
            )}
          </button>

          {error && (
            <div className="error-message" style={{ marginTop: '20px' }}>
              {error}
            </div>
          )}
        </div>

        {/* Results Section */}
        <div className="card">
          <h3 style={{ marginBottom: '20px', color: '#333' }}>
            📊 Analysis Results
          </h3>

          {results ? (
            <div>
              {/* Threat Level */}
              <div style={{ marginBottom: '20px', textAlign: 'center' }}>
                <div className={`threat-level-indicator ${getThreatLevelClass(getThreatLevel(results.detections))}`}>
                  {getThreatLevel(results.detections)}
                </div>
              </div>

              {/* Annotated Image */}
              {results.annotated && (
                <div style={{ marginBottom: '20px' }}>
                  <h4 style={{ marginBottom: '10px', color: '#333' }}>Annotated Image</h4>
                  <img
                    src={`data:image/jpeg;base64,${results.annotated}`}
                    alt="Annotated"
                    style={{
                      width: '100%',
                      maxHeight: '400px',
                      objectFit: 'contain',
                      borderRadius: '10px',
                      border: '1px solid #ddd'
                    }}
                  />
                </div>
              )}

              {/* Detection Details */}
              <div>
                <h4 style={{ marginBottom: '15px', color: '#333' }}>
                  Detections ({results.detections.length})
                </h4>
                
                {results.detections.length === 0 ? (
                  <div style={{ textAlign: 'center', color: '#666', padding: '20px' }}>
                    No objects detected
                  </div>
                ) : (
                  <div className="detection-list">
                    {results.detections.map((detection, index) => (
                      <div key={index} className={`detection-item ${detection.type}`}>
                        <div className="detection-header">
                          <span className="detection-class">{detection.class}</span>
                          <span className="detection-confidence">
                            {(detection.confidence * 100).toFixed(1)}%
                          </span>
                        </div>
                        <div style={{ fontSize: '0.9rem', color: '#666' }}>
                          Type: {detection.type}
                          <br />
                          Box: [{detection.box.join(', ')}]
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Model Info */}
              {results.model && (
                <div style={{ marginTop: '20px', padding: '15px', backgroundColor: '#f8f9fa', borderRadius: '10px' }}>
                  <h5 style={{ marginBottom: '10px', color: '#333' }}>Model Information</h5>
                  <div style={{ fontSize: '0.9rem', color: '#666' }}>
                    Model: {results.model.model_path || 'Unknown'}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div style={{ textAlign: 'center', color: '#666', padding: '40px' }}>
              <div style={{ fontSize: '3rem', marginBottom: '10px' }}>🤖</div>
              <div>Upload an image to see AI analysis results</div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ThreatAnalysis;
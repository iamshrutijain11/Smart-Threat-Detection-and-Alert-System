import React from 'react';

const DetectionList = ({ detections = [], title = "Recent Detections" }) => {
  const getDetectionIcon = (type) => {
    switch (type) {
      case 'person': return '👤';
      case 'weapon': return '⚔️';
      case 'bag': return '🎒';
      default: return '📦';
    }
  };

  const getDetectionColor = (type) => {
    switch (type) {
      case 'person': return '#28a745';
      case 'weapon': return '#dc3545';
      case 'bag': return '#ffc107';
      default: return '#667eea';
    }
  };

  const formatConfidence = (confidence) => {
    if (typeof confidence === 'number') {
      return `${(confidence * 100).toFixed(1)}%`;
    }
    return 'N/A';
  };

  return (
    <div className="card">
      <h3 style={{ marginBottom: '20px', color: '#333' }}>
        {getDetectionIcon('detection')} {title}
      </h3>
      
      <div className="detection-list">
        {detections.length === 0 ? (
          <div style={{ textAlign: 'center', color: '#666', padding: '40px' }}>
            <div style={{ fontSize: '3rem', marginBottom: '10px' }}>🔍</div>
            <div>No detections yet</div>
            <div style={{ fontSize: '0.9rem', marginTop: '5px' }}>
              Start the stream to see live detections
            </div>
          </div>
        ) : (
          detections.map((detection, index) => (
            <div 
              key={index} 
              className={`detection-item ${detection.type}`}
              style={{ borderLeftColor: getDetectionColor(detection.type) }}
            >
              <div className="detection-header">
                <div style={{ display: 'flex', alignItems: 'center' }}>
                  <span style={{ fontSize: '1.2rem', marginRight: '8px' }}>
                    {getDetectionIcon(detection.type)}
                  </span>
                  <span className="detection-class">
                    {detection.class || detection.type}
                  </span>
                </div>
                
                {detection.confidence && (
                  <span className="detection-confidence">
                    {formatConfidence(detection.confidence)}
                  </span>
                )}
              </div>
              
              <div style={{ fontSize: '0.9rem', color: '#666' }}>
                {detection.type === 'bag' && detection.status && (
                  <div>
                    Status: <strong>{detection.status.replace('_', ' ')}</strong>
                    {detection.unattended_time && (
                      <span> ({detection.unattended_time}s unattended)</span>
                    )}
                  </div>
                )}
                
                {detection.threat_level && (
                  <div>
                    Threat Level: <strong style={{ color: getDetectionColor('weapon') }}>
                      {detection.threat_level}
                    </strong>
                  </div>
                )}
                
                {detection.box && (
                  <div style={{ fontSize: '0.8rem', marginTop: '5px' }}>
                    Position: [{detection.box.join(', ')}]
                  </div>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default DetectionList;
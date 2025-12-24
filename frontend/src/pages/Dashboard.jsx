import React, { useState, useEffect } from 'react';
import LiveStream from '../components/LiveStream';
import ThreatCard from '../components/ThreatCard';
import DetectionList from '../components/DetectionList';
import axios from 'axios';

const Dashboard = () => {
  const [systemStatus, setSystemStatus] = useState(null);
  const [recentDetections, setRecentDetections] = useState([]);
  const [stats, setStats] = useState({
    totalObjects: 0,
    persons: 0,
    threats: 0,
    uptime: '00:00:00'
  });

  useEffect(() => {
    fetchSystemStatus();
    const interval = setInterval(fetchSystemStatus, 5000); // Update every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchSystemStatus = async () => {
    try {
      const response = await axios.get('/status');
      setSystemStatus(response.data);
    } catch (error) {
      console.error('Failed to fetch system status:', error);
    }
  };

  // Listen for WebSocket data to update detections
  useEffect(() => {
    const handleStreamData = (event) => {
      if (event.detail && event.detail.metadata && event.detail.metadata.detections) {
        const detections = event.detail.metadata.detections;
        setRecentDetections(prev => [...detections, ...prev].slice(0, 10)); // Keep last 10
        
        // Update stats
        setStats(prev => ({
          ...prev,
          totalObjects: event.detail.metadata.total_objects || 0,
          persons: event.detail.metadata.persons || 0,
          threats: detections.filter(d => d.type === 'weapon').length
        }));
      }
    };

    window.addEventListener('streamData', handleStreamData);
    return () => window.removeEventListener('streamData', handleStreamData);
  }, []);

  const getSystemStatusColor = () => {
    if (!systemStatus) return '#6c757d';
    if (systemStatus.running) return '#28a745';
    return '#ffc107';
  };

  const getSystemStatusText = () => {
    if (!systemStatus) return 'Unknown';
    if (systemStatus.running) return 'Active';
    return 'Idle';
  };

  return (
    <div className="container">
      <div className="page-header">
        <h1>🛡️ Smart Threat Detection Dashboard</h1>
        <p>Real-time AI-powered security monitoring system</p>
      </div>

      {/* System Status Cards */}
      <div className="stats-grid">
        <ThreatCard
          title="System Status"
          value={getSystemStatusText()}
          icon="🔧"
          color={getSystemStatusColor()}
          subtitle={systemStatus?.mode ? `${systemStatus.mode} mode` : ''}
        />
        <ThreatCard
          title="Objects Detected"
          value={stats.totalObjects}
          icon="📦"
          color="#667eea"
        />
        <ThreatCard
          title="Persons"
          value={stats.persons}
          icon="👥"
          color="#28a745"
        />
        <ThreatCard
          title="Threats"
          value={stats.threats}
          icon="⚠️"
          color="#dc3545"
        />
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-2">
        {/* Live Stream */}
        <div>
          <h2 style={{ color: 'white', marginBottom: '20px' }}>
            📹 Live Stream
          </h2>
          <LiveStream />
        </div>

        {/* Recent Detections */}
        <div>
          <h2 style={{ color: 'white', marginBottom: '20px' }}>
            🔍 Recent Detections
          </h2>
          <DetectionList detections={recentDetections} />
        </div>
      </div>

      {/* System Information */}
      <div className="card" style={{ marginTop: '20px' }}>
        <h3 style={{ marginBottom: '20px', color: '#333' }}>
          ℹ️ System Information
        </h3>
        
        <div className="grid grid-3">
          <div>
            <strong>Camera Source:</strong>
            <div style={{ color: '#666' }}>
              {systemStatus?.camera_source || 'Not connected'}
            </div>
          </div>
          
          <div>
            <strong>Model Status:</strong>
            <div style={{ color: '#666' }}>
              {systemStatus?.model_loaded ? 'Loaded' : 'Not loaded'}
            </div>
          </div>
          
          <div>
            <strong>Tracked Objects:</strong>
            <div style={{ color: '#666' }}>
              {systemStatus?.total_tracked_objects || 0}
            </div>
          </div>
        </div>

        {systemStatus?.mobile_ip && (
          <div style={{ marginTop: '15px' }}>
            <strong>Mobile Camera IP:</strong>
            <div style={{ color: '#666', fontFamily: 'monospace' }}>
              {systemStatus.mobile_ip}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
import React, { useState, useEffect } from 'react';

const IncidentHistory = () => {
  const [incidents, setIncidents] = useState([]);
  const [filter, setFilter] = useState('all');
  const [sortBy, setSortBy] = useState('timestamp');

  // Mock data - in real app, this would come from your backend
  useEffect(() => {
    const mockIncidents = [
      {
        id: 1,
        timestamp: new Date('2024-12-24T10:30:00'),
        type: 'weapon',
        description: 'Knife detected in security zone',
        severity: 'critical',
        location: 'Camera 1 - Main Entrance',
        status: 'resolved'
      },
      {
        id: 2,
        timestamp: new Date('2024-12-24T09:15:00'),
        type: 'bag',
        description: 'Unattended bag detected for 30+ minutes',
        severity: 'high',
        location: 'Camera 2 - Waiting Area',
        status: 'investigating'
      },
      {
        id: 3,
        timestamp: new Date('2024-12-24T08:45:00'),
        type: 'person',
        description: 'Unauthorized person in restricted area',
        severity: 'medium',
        location: 'Camera 3 - Restricted Zone',
        status: 'resolved'
      },
      {
        id: 4,
        timestamp: new Date('2024-12-23T16:20:00'),
        type: 'bag',
        description: 'Suspicious bag left unattended',
        severity: 'medium',
        location: 'Camera 1 - Main Entrance',
        status: 'false_alarm'
      },
      {
        id: 5,
        timestamp: new Date('2024-12-23T14:10:00'),
        type: 'weapon',
        description: 'Scissors detected in carry-on screening',
        severity: 'high',
        location: 'Camera 4 - Security Checkpoint',
        status: 'resolved'
      }
    ];
    setIncidents(mockIncidents);
  }, []);

  const getIncidentIcon = (type) => {
    switch (type) {
      case 'weapon': return '⚔️';
      case 'bag': return '🎒';
      case 'person': return '👤';
      default: return '⚠️';
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical': return '#dc3545';
      case 'high': return '#fd7e14';
      case 'medium': return '#ffc107';
      case 'low': return '#28a745';
      default: return '#6c757d';
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'resolved': return '#28a745';
      case 'investigating': return '#ffc107';
      case 'false_alarm': return '#6c757d';
      default: return '#dc3545';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'resolved': return '✅';
      case 'investigating': return '🔍';
      case 'false_alarm': return '❌';
      default: return '⏳';
    }
  };

  const filteredIncidents = incidents.filter(incident => {
    if (filter === 'all') return true;
    return incident.type === filter || incident.severity === filter || incident.status === filter;
  });

  const sortedIncidents = [...filteredIncidents].sort((a, b) => {
    switch (sortBy) {
      case 'timestamp':
        return new Date(b.timestamp) - new Date(a.timestamp);
      case 'severity':
        const severityOrder = { critical: 4, high: 3, medium: 2, low: 1 };
        return severityOrder[b.severity] - severityOrder[a.severity];
      case 'type':
        return a.type.localeCompare(b.type);
      default:
        return 0;
    }
  });

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleString();
  };

  const getIncidentStats = () => {
    const total = incidents.length;
    const critical = incidents.filter(i => i.severity === 'critical').length;
    const resolved = incidents.filter(i => i.status === 'resolved').length;
    const investigating = incidents.filter(i => i.status === 'investigating').length;

    return { total, critical, resolved, investigating };
  };

  const stats = getIncidentStats();

  return (
    <div className="container">
      <div className="page-header">
        <h1>📋 Incident History</h1>
        <p>Review and manage security incidents detected by the AI system</p>
      </div>

      {/* Statistics Cards */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-number" style={{ color: '#667eea' }}>{stats.total}</div>
          <div className="stat-label">Total Incidents</div>
        </div>
        <div className="stat-card">
          <div className="stat-number" style={{ color: '#dc3545' }}>{stats.critical}</div>
          <div className="stat-label">Critical</div>
        </div>
        <div className="stat-card">
          <div className="stat-number" style={{ color: '#28a745' }}>{stats.resolved}</div>
          <div className="stat-label">Resolved</div>
        </div>
        <div className="stat-card">
          <div className="stat-number" style={{ color: '#ffc107' }}>{stats.investigating}</div>
          <div className="stat-label">Investigating</div>
        </div>
      </div>

      {/* Filters and Controls */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '15px' }}>
          <div>
            <label style={{ marginRight: '10px', fontWeight: 'bold' }}>Filter:</label>
            <select 
              value={filter} 
              onChange={(e) => setFilter(e.target.value)}
              style={{ padding: '8px', borderRadius: '5px', border: '1px solid #ddd' }}
            >
              <option value="all">All Incidents</option>
              <option value="weapon">Weapons</option>
              <option value="bag">Bags</option>
              <option value="person">Persons</option>
              <option value="critical">Critical</option>
              <option value="high">High Priority</option>
              <option value="resolved">Resolved</option>
              <option value="investigating">Investigating</option>
            </select>
          </div>

          <div>
            <label style={{ marginRight: '10px', fontWeight: 'bold' }}>Sort by:</label>
            <select 
              value={sortBy} 
              onChange={(e) => setSortBy(e.target.value)}
              style={{ padding: '8px', borderRadius: '5px', border: '1px solid #ddd' }}
            >
              <option value="timestamp">Timestamp</option>
              <option value="severity">Severity</option>
              <option value="type">Type</option>
            </select>
          </div>
        </div>
      </div>

      {/* Incidents List */}
      <div className="card">
        <h3 style={{ marginBottom: '20px', color: '#333' }}>
          📋 Incidents ({sortedIncidents.length})
        </h3>

        {sortedIncidents.length === 0 ? (
          <div style={{ textAlign: 'center', color: '#666', padding: '40px' }}>
            <div style={{ fontSize: '3rem', marginBottom: '10px' }}>📋</div>
            <div>No incidents found</div>
            <div style={{ fontSize: '0.9rem', marginTop: '5px' }}>
              {filter !== 'all' ? 'Try adjusting your filters' : 'All clear! No incidents to report.'}
            </div>
          </div>
        ) : (
          <div className="detection-list">
            {sortedIncidents.map((incident) => (
              <div key={incident.id} className="detection-item">
                <div className="detection-header">
                  <div style={{ display: 'flex', alignItems: 'center' }}>
                    <span style={{ fontSize: '1.2rem', marginRight: '8px' }}>
                      {getIncidentIcon(incident.type)}
                    </span>
                    <div>
                      <div className="detection-class">
                        Incident #{incident.id}
                      </div>
                      <div style={{ fontSize: '0.8rem', color: '#666' }}>
                        {formatTimestamp(incident.timestamp)}
                      </div>
                    </div>
                  </div>
                  
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span 
                      className="detection-confidence"
                      style={{ 
                        backgroundColor: getSeverityColor(incident.severity),
                        color: 'white',
                        textTransform: 'uppercase',
                        fontWeight: 'bold'
                      }}
                    >
                      {incident.severity}
                    </span>
                    <span 
                      style={{ 
                        display: 'flex',
                        alignItems: 'center',
                        color: getStatusColor(incident.status),
                        fontWeight: 'bold'
                      }}
                    >
                      {getStatusIcon(incident.status)} {incident.status.replace('_', ' ')}
                    </span>
                  </div>
                </div>
                
                <div style={{ marginTop: '10px' }}>
                  <div style={{ fontWeight: 'bold', marginBottom: '5px' }}>
                    {incident.description}
                  </div>
                  <div style={{ fontSize: '0.9rem', color: '#666' }}>
                    📍 Location: {incident.location}
                  </div>
                </div>

                <div style={{ marginTop: '15px', display: 'flex', gap: '10px' }}>
                  <button className="btn btn-primary" style={{ fontSize: '0.8rem', padding: '5px 10px' }}>
                    View Details
                  </button>
                  {incident.status === 'investigating' && (
                    <button className="btn btn-success" style={{ fontSize: '0.8rem', padding: '5px 10px' }}>
                      Mark Resolved
                    </button>
                  )}
                  <button className="btn btn-secondary" style={{ fontSize: '0.8rem', padding: '5px 10px' }}>
                    Export Report
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default IncidentHistory;
import React from 'react';

const ThreatCard = ({ title, value, icon, color = '#667eea', subtitle }) => {
  return (
    <div className="stat-card">
      <div style={{ fontSize: '2rem', marginBottom: '10px' }}>{icon}</div>
      <div className="stat-number" style={{ color }}>{value}</div>
      <div className="stat-label">{title}</div>
      {subtitle && (
        <div style={{ fontSize: '0.8rem', color: '#999', marginTop: '5px' }}>
          {subtitle}
        </div>
      )}
    </div>
  );
};

export default ThreatCard;
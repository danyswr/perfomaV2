import React from 'react';

const SystemStats = ({ stats }) => {
  if (!stats) {
    return (
      <div className="system-stats">
        <h2>System Statistics</h2>
        <p>Loading system statistics...</p>
      </div>
    );
  }

  return (
    <div className="system-stats">
      <h2>System Statistics</h2>
      <div className="stats-grid">
        <div className="stat-card">
          <h3>CPU Usage</h3>
          <p className="stat-value">{stats.cpu_percent?.toFixed(1) || 0}%</p>
        </div>
        <div className="stat-card">
          <h3>Memory Usage</h3>
          <p className="stat-value">{stats.memory_percent?.toFixed(1) || 0}%</p>
        </div>
        <div className="stat-card">
          <h3>Process Memory</h3>
          <p className="stat-value">{stats.process_memory_mb || 0} MB</p>
        </div>
        <div className="stat-card">
          <h3>Scan Status</h3>
          <p className={`stat-value ${stats.running ? 'running' : 'stopped'}`}>
            {stats.running ? 'RUNNING' : 'STOPPED'}
          </p>
        </div>
        <div className="stat-card">
          <h3>Active Connections</h3>
          <p className="stat-value">{stats.active_connections || 0}</p>
        </div>
      </div>
    </div>
  );
};

export default SystemStats;
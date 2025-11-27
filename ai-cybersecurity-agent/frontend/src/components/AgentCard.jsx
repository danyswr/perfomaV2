import React, { useState } from 'react';

const AgentCard = ({ agentId, state, onAssignCommands }) => {
  const [command, setCommand] = useState('');

  const getStatusColor = (status) => {
    switch (status) {
      case 'RUNNING': return 'status-running';
      case 'IDLE': return 'status-idle';
      case 'PAUSED': return 'status-paused';
      case 'ERROR': return 'status-error';
      case 'COMPLETED': return 'status-completed';
      default: return 'status-idle';
    }
  };

  const handleAssignCommand = () => {
    if (command.trim()) {
      const commands = { [agentId]: `RUN ${command}` };
      onAssignCommands(commands);
      setCommand('');
    }
  };

  const formatTime = (seconds) => {
    if (!seconds) return '0s';
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}m ${secs}s`;
  };

  if (!state) {
    return (
      <div className="agent-card">
        <h3>Agent {agentId}</h3>
        <p>Loading...</p>
      </div>
    );
  }

  return (
    <div className="agent-card">
      <h3>
        <span className={`status-indicator ${getStatusColor(state.status)}`}></span>
        Agent {agentId}
      </h3>
      
      <div className="agent-info">
        <p>Model: <span>{state.model_name || 'N/A'}</span></p>
        <p>Status: <span>{state.status}</span></p>
        <p>Progress: <span>{state.progress?.toFixed(1) || 0}%</span></p>
        <p>Memory: <span>{state.memory_usage?.toFixed(1) || 0}%</span></p>
        <p>CPU: <span>{state.cpu_usage?.toFixed(1) || 0}%</span></p>
        <p>Execution Time: <span>{formatTime(state.execution_time)}</span></p>
        <p>Last Execute: <span>{state.last_execute || 'Never'}</span></p>
      </div>
      
      <div className="progress-bar">
        <div 
          className="progress-bar-fill" 
          style={{ width: `${state.progress || 0}%` }}
        ></div>
      </div>
      
      <div className="agent-controls">
        <input
          type="text"
          className="command-input"
          value={command}
          onChange={(e) => setCommand(e.target.value)}
          placeholder="Enter command (e.g., nmap -sV target.com)"
          onKeyPress={(e) => e.key === 'Enter' && handleAssignCommand()}
        />
        <button className="command-btn" onClick={handleAssignCommand}>
          Assign Command
        </button>
      </div>
    </div>
  );
};

export default AgentCard;
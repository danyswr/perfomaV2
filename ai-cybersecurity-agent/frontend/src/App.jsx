import React, { useState, useEffect } from 'react';
import axios from 'axios';
import AgentCard from './components/AgentCard';
import LiveChat from './components/LiveChat';
import SystemStats from './components/SystemStats';
import ScanConfig from './components/ScanConfig';
import './App.css';

const API_BASE_URL = '/api';

function App() {
  const [agentStates, setAgentStates] = useState({});
  const [systemStats, setSystemStats] = useState({});
  const [scanConfig, setScanConfig] = useState({
    target: '',
    targetType: 'domain',
    customInstructions: '',
    mode: 'normal',
    selectedModels: []
  });
  const [apiKeys, setApiKeys] = useState({
    openrouter: '',
    openai: '',
    anthropic: '',
    google: ''
  });
  const [apiKeyStatus, setApiKeyStatus] = useState({});
  const [isTestingApiKey, setIsTestingApiKey] = useState(false);
  const [isScanning, setIsScanning] = useState(false);
  const [numAgents, setNumAgents] = useState(3);
  const [wsConnection, setWsConnection] = useState(null);

  // Test API key function
  const testApiKey = async (apiKey, model = "openai/gpt-4o") => {
    setIsTestingApiKey(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/test-api-key`, {
        api_key: apiKey,
        model_name: model
      });
      setApiKeyStatus(prev => ({
        ...prev,
        [model]: { status: response.data.status, message: response.data.message }
      }));
      return response.data;
    } catch (error) {
      console.error('Error testing API key:', error);
      setApiKeyStatus(prev => ({
        ...prev,
        [model]: { status: 'error', message: error.response?.data?.message || 'Error testing API key' }
      }));
      return { status: 'error', message: error.response?.data?.message || 'Error testing API key' };
    } finally {
      setIsTestingApiKey(false);
    }
  };

  // Connect to WebSocket for real-time updates
  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws/agent-monitor');
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setAgentStates(data.agent_states || {});
      setSystemStats(data.system_stats || {});
    };
    
    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
    
    setWsConnection(ws);
    
    return () => {
      if (ws) {
        ws.close();
      }
    };
  }, []);

  const handleConfigureScan = async () => {
    try {
      await axios.post(`${API_BASE_URL}/configure-scan`, scanConfig);
      alert('Scan configured successfully!');
    } catch (error) {
      console.error('Error configuring scan:', error);
      alert('Error configuring scan');
    }
  };

  const handleCreateAgents = async () => {
    try {
      await axios.post(`${API_BASE_URL}/create-agents`, {
        num_agents: numAgents,
        model_names: scanConfig.selectedModels
      });
      alert(`Created ${numAgents} agents successfully!`);
    } catch (error) {
      console.error('Error creating agents:', error);
      alert('Error creating agents');
    }
  };

  const handleStartScan = async () => {
    try {
      await axios.post(`${API_BASE_URL}/start-scan`);
      setIsScanning(true);
      alert('Scan started successfully!');
    } catch (error) {
      console.error('Error starting scan:', error);
      alert('Error starting scan');
    }
  };

  const handleStopScan = async () => {
    try {
      await axios.post(`${API_BASE_URL}/stop-scan`);
      setIsScanning(false);
      alert('Scan stopped successfully!');
    } catch (error) {
      console.error('Error stopping scan:', error);
      alert('Error stopping scan');
    }
  };

  const handleAssignCommands = async (commands) => {
    try {
      await axios.post(`${API_BASE_URL}/assign-commands`, { commands });
      alert('Commands assigned successfully!');
    } catch (error) {
      console.error('Error assigning commands:', error);
      alert('Error assigning commands');
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>AI Cybersecurity Autonomous Agent System</h1>
      </header>
      
      <main className="app-main">
        <div className="config-section">
          <h2>Scan Configuration</h2>
          <ScanConfig 
            config={scanConfig} 
            onChange={setScanConfig}
            onConfigure={handleConfigureScan}
            onCreateAgents={handleCreateAgents}
            numAgents={numAgents}
            setNumAgents={setNumAgents}
            apiKeys={apiKeys}
            setApiKeys={setApiKeys}
            testApiKey={testApiKey}
            apiKeyStatus={apiKeyStatus}
            isTestingApiKey={isTestingApiKey}
          />
          
          <div className="scan-controls">
            <button 
              onClick={handleStartScan} 
              disabled={isScanning}
              className="btn btn-start"
            >
              Start Scan
            </button>
            <button 
              onClick={handleStopScan} 
              disabled={!isScanning}
              className="btn btn-stop"
            >
              Stop Scan
            </button>
          </div>
        </div>
        
        <div className="stats-section">
          <SystemStats stats={systemStats} />
        </div>
        
        <div className="agents-section">
          <h2>Agents ({Object.keys(agentStates).length})</h2>
          <div className="agents-grid">
            {Object.entries(agentStates).map(([agentId, state]) => (
              <AgentCard 
                key={agentId} 
                agentId={agentId} 
                state={state} 
                onAssignCommands={handleAssignCommands}
              />
            ))}
          </div>
        </div>
        
        <div className="chat-section">
          <LiveChat />
        </div>
      </main>
    </div>
  );
}

export default App;
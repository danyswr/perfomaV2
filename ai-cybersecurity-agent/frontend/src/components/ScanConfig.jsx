import React, { useState } from 'react';

const ScanConfig = ({ config, onChange, onConfigure, onCreateAgents, numAgents, setNumAgents, apiKeys, setApiKeys, testApiKey, apiKeyStatus, isTestingApiKey }) => {
  const [selectedModelForTest, setSelectedModelForTest] = useState("openai/gpt-4o");

  const handleChange = (field, value) => {
    onChange({ ...config, [field]: value });
  };

  const handleApiKeyChange = (provider, value) => {
    setApiKeys(prev => ({ ...prev, [provider]: value }));
  };

  const handleTestApiKey = async () => {
    if (!apiKeys.openrouter) {
      alert('Please enter an API key first');
      return;
    }
    await testApiKey(apiKeys.openrouter, selectedModelForTest);
  };

  const modelOptions = [
    "meta-llama/llama-3.1-70b-instruct",
    "openai/gpt-4o",
    "google/gemini-pro",
    "anthropic/claude-3.5-sonnet",
    "Custom Model"
  ];

  return (
    <div className="scan-config">
      <div className="api-key-section">
        <h3>API Configuration</h3>
        <div className="form-group">
          <label htmlFor="api-key">OpenRouter API Key</label>
          <input
            type="password"
            id="api-key"
            value={apiKeys.openrouter}
            onChange={(e) => handleApiKeyChange('openrouter', e.target.value)}
            placeholder="Enter your OpenRouter API key"
          />
          <div className="api-key-controls">
            <select 
              value={selectedModelForTest} 
              onChange={(e) => setSelectedModelForTest(e.target.value)}
            >
              <option value="openai/gpt-4o">OpenAI GPT-4o</option>
              <option value="meta-llama/llama-3.1-70b-instruct">Meta Llama 3.1 70B</option>
              <option value="google/gemini-pro">Google Gemini Pro</option>
              <option value="anthropic/claude-3.5-sonnet">Anthropic Claude 3.5 Sonnet</option>
            </select>
            <button 
              className="btn btn-test" 
              onClick={handleTestApiKey} 
              disabled={isTestingApiKey}
            >
              {isTestingApiKey ? 'Testing...' : 'Test API Key'}
            </button>
          </div>
          {apiKeyStatus[selectedModelForTest] && (
            <div className={`api-key-status ${apiKeyStatus[selectedModelForTest].status}`}>
              {apiKeyStatus[selectedModelForTest].message}
            </div>
          )}
        </div>
      </div>
      
      <div className="form-group">
        <label htmlFor="target">Target</label>
        <input
          type="text"
          id="target"
          value={config.target}
          onChange={(e) => handleChange('target', e.target.value)}
          placeholder="Enter IP, URL, or domain"
        />
      </div>
      
      <div className="form-group">
        <label htmlFor="targetType">Target Type</label>
        <select
          id="targetType"
          value={config.targetType}
          onChange={(e) => handleChange('targetType', e.target.value)}
        >
          <option value="ip">IP Address</option>
          <option value="domain">Domain/URL</option>
          <option value="path">Path</option>
        </select>
      </div>
      
      <div className="form-group">
        <label htmlFor="mode">Mode</label>
        <select
          id="mode"
          value={config.mode}
          onChange={(e) => handleChange('mode', e.target.value)}
        >
          <option value="normal">Normal</option>
          <option value="stealth">Stealth</option>
          <option value="aggressive">Aggressive</option>
        </select>
      </div>
      
      <div className="form-group">
        <label htmlFor="numAgents">Number of Agents (1-10)</label>
        <input
          type="number"
          id="numAgents"
          min="1"
          max="10"
          value={numAgents}
          onChange={(e) => setNumAgents(Math.min(10, Math.max(1, parseInt(e.target.value) || 1)))}
        />
      </div>
      
      <div className="form-group">
        <label htmlFor="customInstructions">Custom Instructions</label>
        <textarea
          id="customInstructions"
          value={config.customInstructions}
          onChange={(e) => handleChange('customInstructions', e.target.value)}
          placeholder="Enter specific instructions for the AI agents..."
        />
      </div>
      
      <div className="form-group">
        <label>Selected Models</label>
        <div className="model-selector">
          {modelOptions.map((model, index) => (
            <label key={index} className="model-option">
              <input
                type="checkbox"
                checked={config.selectedModels.includes(model)}
                onChange={(e) => {
                  if (e.target.checked) {
                    handleChange('selectedModels', [...config.selectedModels, model]);
                  } else {
                    handleChange('selectedModels', config.selectedModels.filter(m => m !== model));
                  }
                }}
              />
              {model}
            </label>
          ))}
        </div>
      </div>
      
      <div className="config-actions">
        <button className="btn btn-primary" onClick={onConfigure}>
          Configure Scan
        </button>
        <button className="btn btn-secondary" onClick={onCreateAgents}>
          Create Agents
        </button>
      </div>
    </div>
  );
};

export default ScanConfig;
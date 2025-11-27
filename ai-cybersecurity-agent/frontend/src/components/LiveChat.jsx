import React, { useState, useEffect, useRef } from 'react';

const LiveChat = () => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [wsConnection, setWsConnection] = useState(null);
  const messagesEndRef = useRef(null);

  // Connect to WebSocket for live chat
  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws/live-chat');
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setMessages(prev => [...prev, {
        id: Date.now(),
        text: data.content,
        type: data.type,
        timestamp: new Date().toLocaleTimeString()
      }]);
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

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = () => {
    if (inputMessage.trim() && wsConnection) {
      // Add message to UI immediately
      setMessages(prev => [...prev, {
        id: Date.now(),
        text: inputMessage,
        type: 'user',
        timestamp: new Date().toLocaleTimeString()
      }]);
      
      // Send to WebSocket
      wsConnection.send(inputMessage);
      setInputMessage('');
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSendMessage();
    }
  };

  return (
    <div className="live-chat">
      <h3>Live Chat</h3>
      <div className="chat-messages">
        {messages.map((message) => (
          <div 
            key={message.id} 
            className={`message ${message.type === 'user' ? 'user-message' : 'ai-message'}`}
          >
            <div className="message-header">
              <span className="message-type">{message.type === 'user' ? 'You' : 'AI Agent'}</span>
              <span className="message-time">{message.timestamp}</span>
            </div>
            <div className="message-content">{message.text}</div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>
      
      <div className="chat-input">
        <input
          type="text"
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Type your message... (/chat, /queue list, /queue rm 1, /queue add, /queue edit 1)"
        />
        <button onClick={handleSendMessage}>Send</button>
      </div>
      
      <div className="chat-commands">
        <h4>Available Commands:</h4>
        <ul>
          <li><strong>/chat</strong> - Real-time communication with models</li>
          <li><strong>/queue list</strong> - List pending instructions</li>
          <li><strong>/queue rm &lt;index&gt;</strong> - Remove instruction from queue</li>
          <li><strong>/queue add {"{...}"}</strong> - Add instruction to queue</li>
          <li><strong>/queue edit &lt;index&gt; {"{...}"}</strong> - Edit existing instruction</li>
        </ul>
      </div>
    </div>
  );
};

export default LiveChat;
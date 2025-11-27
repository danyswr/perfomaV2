from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import asyncio
import json
import threading
import time
import aiohttp

from .main_orchestrator import CybersecurityAIOrchestrator
from .agent_manager import AgentMode

app = FastAPI(title="AI Cybersecurity Agent API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global orchestrator instance
orchestrator = CybersecurityAIOrchestrator()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

manager = ConnectionManager()

# Pydantic models for request validation
class ScanConfig(BaseModel):
    target: str
    target_type: str
    custom_instructions: str = ""
    mode: str = "normal"
    selected_models: Optional[List[str]] = None

class CommandRequest(BaseModel):
    commands: Dict[str, str]

class AgentControl(BaseModel):
    agent_id: int
    action: str  # "start", "stop", "pause", "resume"

@app.get("/")
async def root():
    return {"message": "AI Cybersecurity Agent API", "version": "1.0.0"}

@app.post("/api/configure-scan")
async def configure_scan(config: ScanConfig):
    """Configure the security scan parameters"""
    orchestrator.configure_scan(
        target=config.target,
        target_type=config.target_type,
        custom_instructions=config.custom_instructions,
        mode=config.mode,
        selected_models=config.selected_models
    )
    return {"status": "success", "message": "Scan configured successfully"}

@app.post("/api/create-agents")
async def create_agents(num_agents: int, model_names: Optional[List[str]] = None):
    """Create the specified number of agents"""
    if num_agents < 1 or num_agents > 10:
        raise HTTPException(status_code=400, detail="Number of agents must be between 1 and 10")
    
    orchestrator.create_agents(num_agents, model_names)
    return {"status": "success", "message": f"Created {num_agents} agents"}

@app.post("/api/start-scan")
async def start_scan():
    """Start the security scanning process"""
    result = orchestrator.start_scan()
    return {"status": "success", "message": result}

@app.post("/api/stop-scan")
async def stop_scan():
    """Stop the security scanning process"""
    result = orchestrator.stop_scan()
    return {"status": "success", "message": result}

@app.get("/api/agent-states")
async def get_agent_states():
    """Get states of all agents"""
    states = orchestrator.get_agent_states()
    return {"agent_states": states}

@app.post("/api/assign-commands")
async def assign_commands(request: CommandRequest):
    """Assign commands to agents"""
    results = orchestrator.assign_commands(request.commands)
    return {"assignment_results": results}

@app.post("/api/process-queue")
async def process_queue_command(command: str):
    """Process queue commands"""
    result = orchestrator.process_queue_command(command)
    return {"result": result}

@app.get("/api/system-stats")
async def get_system_stats():
    """Get system-wide statistics"""
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    
    stats = {
        "cpu_percent": psutil.cpu_percent(),
        "memory_percent": psutil.virtual_memory().percent,
        "process_memory_mb": round(process.memory_info().rss / 1024 / 1024, 2),
        "running": orchestrator.is_running,
        "active_connections": len(manager.active_connections)
    }
    
    return stats

@app.websocket("/ws/agent-monitor")
async def websocket_agent_monitor(websocket: WebSocket):
    """WebSocket endpoint for real-time agent monitoring"""
    await manager.connect(websocket)
    try:
        while True:
            # Send agent states every 2 seconds
            states = orchestrator.get_agent_states()
            system_stats = await get_system_stats()
            
            message = {
                "agent_states": states,
                "system_stats": system_stats,
                "timestamp": time.time()
            }
            
            await manager.send_personal_message(json.dumps(message), websocket)
            await asyncio.sleep(2)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.websocket("/ws/live-chat")
async def websocket_live_chat(websocket: WebSocket):
    """WebSocket endpoint for live chat with the AI"""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            
            # Check if it's a queue command
            if data.startswith("/queue"):
                result = orchestrator.process_queue_command(data)
                response = {"type": "queue_response", "content": result}
            else:
                # Regular chat message - in a real implementation, this would
                # communicate with the AI model
                response = {"type": "chat_response", "content": f"Received: {data}"}
            
            await manager.send_personal_message(json.dumps(response), websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/api/generate-report")
async def generate_report():
    """Generate final security report"""
    report_path = orchestrator.generate_final_report()
    return {"status": "success", "report_path": report_path}

@app.get("/api/logs")
async def get_logs():
    """Get recent log entries"""
    # In a real implementation, this would return actual log entries
    return {"logs": []}

@app.post("/api/test-api-key")
async def test_api_key(api_key: str, model_name: str = "openai/gpt-4o"):
    """Test if the API key is valid for a specific model"""
    try:
        # Using OpenRouter API as an example
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model_name,
            "messages": [
                {"role": "user", "content": "Test if API key is working. Respond with just 'API key is valid' if successful."}
            ],
            "max_tokens": 10
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post("https://openrouter.ai/api/v1/chat/completions", 
                                  headers=headers, json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    return {"status": "success", "message": "API key is valid"}
                else:
                    error_text = await response.text()
                    return {"status": "error", "message": f"API key invalid: {error_text}", "status_code": response.status}
    except Exception as e:
        return {"status": "error", "message": f"Error testing API key: {str(e)}"}

# Additional endpoints for agent control
@app.post("/api/agent-control")
async def control_agent(agent_control: AgentControl):
    """Control individual agents"""
    if agent_control.action == "start":
        # In a real implementation, this would start the specific agent
        pass
    elif agent_control.action == "stop":
        # In a real implementation, this would stop the specific agent
        pass
    elif agent_control.action == "pause":
        # In a real implementation, this would pause the specific agent
        pass
    elif agent_control.action == "resume":
        # In a real implementation, this would resume the specific agent
        pass
    
    return {"status": "success", "message": f"Action {agent_control.action} performed on agent {agent_control.agent_id}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
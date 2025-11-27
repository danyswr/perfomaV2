import asyncio
import json
import time
import psutil
import os
import random
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import threading
import queue
from datetime import datetime
import logging
import subprocess

class AgentStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"
    COMPLETED = "completed"

class AgentMode(Enum):
    STEALTH = "stealth"
    AGGRESSIVE = "aggressive"
    NORMAL = "normal"

class AgentMemory:
    """Individual memory for each agent"""
    def __init__(self):
        self.knowledge_base = []
        self.conversation_history = []
        self.findings = []
        self.executed_commands = []
        self.resources = {}
        
    def add_knowledge(self, entry: str):
        self.knowledge_base.append({
            "timestamp": datetime.now().isoformat(),
            "content": entry
        })
        
    def add_conversation(self, role: str, content: str):
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "role": role,
            "content": content
        })
        
    def add_finding(self, finding: Dict[str, Any]):
        self.findings.append({
            "timestamp": datetime.now().isoformat(),
            "finding": finding
        })
        
    def add_command(self, command: str, result: str):
        self.executed_commands.append({
            "timestamp": datetime.now().isoformat(),
            "command": command,
            "result": result
        })
        
    def get_context(self) -> str:
        """Return relevant context for the agent"""
        context = "AGENT MEMORY CONTEXT:\n"
        context += f"Knowledge Base ({len(self.knowledge_base)} items):\n"
        for item in self.knowledge_base[-5:]:  # Last 5 items
            context += f"- {item['content']}\n"
        
        context += f"\nFindings ({len(self.findings)} items):\n"
        for finding in self.findings[-5:]:  # Last 5 findings
            context += f"- {finding['finding']}\n"
            
        return context

class AgentTemplate:
    """Template for agent security features"""
    def __init__(self, mode="normal"):
        self.mode = mode
        self.stealth_settings = self._get_stealth_settings()
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:89.0) Gecko/20100101 Firefox/89.0"
        ]
        self.proxies = []  # Will be configured per agent
        
    def _get_stealth_settings(self):
        settings = {
            "normal": {
                "timing_randomization": (0.5, 2.0),
                "user_agent_rotation": True,
                "traffic_obfuscation": False,
                "proxy_chain": False
            },
            "stealth": {
                "timing_randomization": (2.0, 5.0),
                "user_agent_rotation": True,
                "traffic_obfuscation": True,
                "proxy_chain": True
            },
            "aggressive": {
                "timing_randomization": (0.1, 0.5),
                "user_agent_rotation": False,
                "traffic_obfuscation": False,
                "proxy_chain": False
            }
        }
        return settings.get(self.mode, settings["normal"])
        
    def get_random_delay(self):
        """Get random delay based on mode"""
        min_delay, max_delay = self.stealth_settings["timing_randomization"]
        return random.uniform(min_delay, max_delay)
        
    def get_random_user_agent(self):
        """Get random user agent if enabled"""
        if self.stealth_settings["user_agent_rotation"]:
            return random.choice(self.user_agents)
        return self.user_agents[0]

@dataclass
class AgentState:
    id: int
    status: AgentStatus
    last_execute: str
    memory_usage: float
    cpu_usage: float
    execution_time: float
    command_queue: List[str]
    current_command: Optional[str] = None
    progress: float = 0.0

class Agent:
    def __init__(self, agent_id: int, model_name: str, mode: AgentMode = AgentMode.NORMAL):
        self.id = agent_id
        self.model_name = model_name
        self.mode = mode
        self.status = AgentStatus.IDLE
        self.last_execute = ""
        self.command_queue = []
        self.current_command = None
        self.execution_start_time = None
        self.progress = 0.0
        self._lock = threading.Lock()
        
        # Initialize agent-specific memory
        self.memory = AgentMemory()
        
        # Initialize agent template with security features
        self.template = AgentTemplate(mode.value)
        
        # Agent-specific proxy configuration (can be set individually)
        self.proxy = None
        
        # Initialize logger for this agent
        self.logger = logging.getLogger(f"Agent_{agent_id}")
        handler = logging.FileHandler(f"logs/agent_{agent_id}.log")
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
        
    def get_resource_usage(self) -> Dict[str, float]:
        """Get current resource usage for this agent"""
        process = psutil.Process(os.getpid())
        return {
            "memory_usage": process.memory_percent(),
            "cpu_usage": process.cpu_percent()
        }
    
    def add_command(self, command: str):
        """Add a command to the agent's queue"""
        with self._lock:
            self.command_queue.append(command)
    
    def get_next_command(self) -> Optional[str]:
        """Get the next command from the queue"""
        with self._lock:
            if self.command_queue:
                return self.command_queue.pop(0)
            return None
    
    def execute_command(self, command: str) -> str:
        """Execute a command and return the result"""
        if command.startswith("RUN "):
            cmd = command[4:].strip()  # Remove "RUN " prefix
            try:
                # Apply timing randomization based on agent's mode
                delay = self.template.get_random_delay()
                time.sleep(delay)  # Apply delay
                
                result = subprocess.run(
                    cmd, 
                    shell=True, 
                    capture_output=True, 
                    text=True, 
                    timeout=300  # 5 minute timeout
                )
                self.last_execute = f"{time.strftime('%Y-%m-%d %H:%M:%S')}: {command}"
                self.current_command = command
                
                # Add command and result to agent's memory
                self.memory.add_command(command, f"Return Code: {result.returncode}\nOutput:\n{result.stdout}\nError:\n{result.stderr}")
                
                return f"Command: {cmd}\nReturn Code: {result.returncode}\nOutput:\n{result.stdout}\nError:\n{result.stderr}"
            except subprocess.TimeoutExpired:
                error_msg = f"Command timed out: {cmd}"
                # Add command and result to agent's memory
                self.memory.add_command(command, error_msg)
                return error_msg
            except Exception as e:
                error_msg = f"Error executing command: {str(e)}"
                # Add command and result to agent's memory
                self.memory.add_command(command, error_msg)
                return error_msg
        else:
            error_msg = f"Invalid command format: {command}. Use RUN <command> format."
            # Add command and result to agent's memory
            self.memory.add_command(command, error_msg)
            return error_msg
    
    def update_state(self) -> AgentState:
        """Update and return the current state of the agent"""
        resources = self.get_resource_usage()
        execution_time = 0
        if self.execution_start_time:
            execution_time = time.time() - self.execution_start_time
            
        return AgentState(
            id=self.id,
            status=self.status,
            last_execute=self.last_execute,
            memory_usage=resources["memory_usage"],
            cpu_usage=resources["cpu_usage"],
            execution_time=execution_time,
            command_queue=self.command_queue.copy(),
            current_command=self.current_command,
            progress=self.progress
        )

class AgentManager:
    def __init__(self, max_agents: int = 10):
        self.max_agents = max_agents
        self.agents: Dict[int, Agent] = {}
        self.shared_knowledge_base = {}
        self.inter_agent_queue = queue.Queue()
        self._lock = threading.Lock()
        
    def create_agent(self, agent_id: int, model_name: str, mode: AgentMode = AgentMode.NORMAL) -> bool:
        """Create a new agent"""
        if agent_id < 1 or agent_id > self.max_agents:
            return False
            
        if agent_id in self.agents:
            return False
            
        with self._lock:
            self.agents[agent_id] = Agent(agent_id, model_name, mode)
        return True
    
    def remove_agent(self, agent_id: int) -> bool:
        """Remove an agent"""
        with self._lock:
            if agent_id in self.agents:
                del self.agents[agent_id]
                return True
        return False
    
    def get_agent_state(self, agent_id: int) -> Optional[AgentState]:
        """Get the state of a specific agent"""
        if agent_id in self.agents:
            return self.agents[agent_id].update_state()
        return None
    
    def get_all_agent_states(self) -> Dict[int, AgentState]:
        """Get states of all agents"""
        states = {}
        for agent_id, agent in self.agents.items():
            states[agent_id] = agent.update_state()
        return states
    
    def assign_commands(self, command_dict: Dict[str, str]) -> Dict[str, str]:
        """Assign commands to agents based on the command dictionary"""
        results = {}
        for agent_id_str, command in command_dict.items():
            try:
                agent_id = int(agent_id_str)
                if agent_id in self.agents:
                    self.agents[agent_id].add_command(command)
                    results[agent_id_str] = f"Command assigned to agent {agent_id}"
                else:
                    results[agent_id_str] = f"Agent {agent_id} does not exist"
            except ValueError:
                results[agent_id_str] = f"Invalid agent ID: {agent_id_str}"
        
        return results
    
    def execute_agent_commands(self) -> Dict[int, str]:
        """Execute next command for each active agent"""
        results = {}
        for agent_id, agent in self.agents.items():
            if agent.status != AgentStatus.RUNNING:
                continue
                
            command = agent.get_next_command()
            if command:
                agent.status = AgentStatus.RUNNING
                if agent.execution_start_time is None:
                    agent.execution_start_time = time.time()
                    
                result = agent.execute_command(command)
                results[agent_id] = result
                
                # Update progress
                agent.progress = min(100.0, agent.progress + 10.0)
                
                # If no more commands, mark as completed
                if not agent.command_queue:
                    agent.status = AgentStatus.COMPLETED
                    agent.progress = 100.0
            else:
                # No commands left, mark as completed
                if agent.status == AgentStatus.RUNNING and not agent.command_queue:
                    agent.status = AgentStatus.COMPLETED
                    agent.progress = 100.0
        
        return results
    
    def share_knowledge(self, source_agent: int, knowledge: Dict[str, Any]):
        """Share knowledge between agents"""
        self.shared_knowledge_base[f"agent_{source_agent}_{time.time()}"] = {
            "timestamp": time.time(),
            "source_agent": source_agent,
            "data": knowledge
        }
    
    def get_shared_knowledge(self) -> Dict[str, Any]:
        """Get all shared knowledge"""
        return self.shared_knowledge_base.copy()
    
    def broadcast_message(self, message: str, exclude_agent: Optional[int] = None):
        """Broadcast a message to all agents"""
        msg = {
            "timestamp": time.time(),
            "message": message,
            "exclude_agent": exclude_agent
        }
        self.inter_agent_queue.put(msg)
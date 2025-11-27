import os
import json
import requests
import time
import asyncio
import aiohttp
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv
from .agent_manager import AgentManager, AgentMode, AgentMemory, AgentTemplate

load_dotenv()

class AIInterface:
    def __init__(self, api_key: str, model_name: str):
        self.api_key = api_key
        self.model_name = model_name
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
    def format_system_prompt(self, target: str, target_type: str, custom_instructions: str, 
                           mode: AgentMode) -> str:
        """Format the system prompt with target information and mode"""
        mode_desc = {
            AgentMode.STEALTH: "STEALTH MODE: Perform operations slowly and carefully to avoid detection",
            AgentMode.AGGRESSIVE: "AGGRESSIVE MODE: Perform intensive and comprehensive scanning",
            AgentMode.NORMAL: "NORMAL MODE: Balance between thoroughness and detection avoidance"
        }
        
        return f"""
You are an autonomous cybersecurity AI agent. Your primary objective is to perform security testing on the target: {target} ({target_type}).

{mode_desc[mode]}

CUSTOM INSTRUCTIONS: {custom_instructions}

COMMAND FORMAT:
- Use RUN <command> to execute system commands
- Example: RUN nmap -sV target.com
- Use JSON format for multiple commands: {{"1": "RUN nikto -h target.com", "2": "RUN nmap -sV target.com"}}
- Use <END!> when objectives are completed
- Use <write>content</write> to save important information to logs

QUEUE COMMANDS:
- /queue list - List pending instructions
- /queue rm <index> - Remove instruction from queue
- /queue add {{...}} - Add instruction to queue
- /queue edit <index> {{...}} - Edit existing instruction

You are part of a multi-agent system. You can collaborate with other agents and share findings.
You have individual memory that contains your knowledge base, findings, and executed commands.
Your memory context will be provided in each request to help maintain continuity.
"""
    
    async def get_completion(self, messages: List[Dict[str, str]], temperature: float = 0.7) -> Optional[str]:
        """Get completion from the AI model"""
        data = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 2048
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(self.base_url, headers=self.headers, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result['choices'][0]['message']['content']
                    else:
                        print(f"Error from API: {response.status}, {await response.text()}")
                        return None
        except Exception as e:
            print(f"Error getting completion: {str(e)}")
            return None

class MultiAgentOrchestrator:
    def __init__(self, agent_manager: AgentManager):
        self.agent_manager = agent_manager
        self.active_sessions = {}
        self.command_queue = []
        self.shared_context = {}
        
    def add_to_queue(self, command_dict: Dict[str, str]):
        """Add commands to the execution queue"""
        self.command_queue.append(command_dict)
        
    def process_queue_command(self, command: str) -> str:
        """Process queue management commands"""
        if command.startswith("/queue list"):
            return f"Queue has {len(self.command_queue)} items: {self.command_queue}"
        elif command.startswith("/queue rm "):
            try:
                index = int(command.split()[2]) - 1  # Convert to 0-based index
                if 0 <= index < len(self.command_queue):
                    removed = self.command_queue.pop(index)
                    return f"Removed command: {removed}"
                else:
                    return "Invalid queue index"
            except (ValueError, IndexError):
                return "Invalid command format. Use: /queue rm <index>"
        elif command.startswith("/queue add "):
            try:
                json_part = " ".join(command.split(" ")[2:])
                cmd_dict = json.loads(json_part)
                self.command_queue.append(cmd_dict)
                return f"Added to queue: {cmd_dict}"
            except json.JSONDecodeError:
                return "Invalid JSON format"
        elif command.startswith("/queue edit "):
            try:
                parts = command.split(" ", 3)
                index = int(parts[2]) - 1  # Convert to 0-based index
                json_part = parts[3]
                cmd_dict = json.loads(json_part)
                if 0 <= index < len(self.command_queue):
                    self.command_queue[index] = cmd_dict
                    return f"Edited queue item {index + 1}: {cmd_dict}"
                else:
                    return "Invalid queue index"
            except (ValueError, IndexError, json.JSONDecodeError):
                return "Invalid command format. Use: /queue edit <index> {json}"
        else:
            return "Unknown queue command. Available: list, rm, add, edit"
    
    async def process_agent_responses(self, agent_results: Dict[int, str]) -> str:
        """Process responses from agents and generate next instructions"""
        context = "Agent Results:\n"
        for agent_id, result in agent_results.items():
            context += f"Agent {agent_id}: {result}\n\n"
            
        # Add shared knowledge
        knowledge = self.agent_manager.get_shared_knowledge()
        if knowledge:
            context += f"Shared Knowledge: {knowledge}\n\n"
            
        # Add queue information
        context += f"Command Queue Length: {len(self.command_queue)}\n"
        
        return context
    
    def extract_commands_from_response(self, response: str) -> Optional[Dict[str, str]]:
        """Extract JSON commands from AI response"""
        # Look for JSON format commands
        import re
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response)
        if json_match:
            try:
                cmd_dict = json.loads(json_match.group())
                # Validate that all keys are numeric strings and values start with RUN
                for k, v in cmd_dict.items():
                    if not k.isdigit():
                        continue
                    if not isinstance(v, str) or not v.startswith("RUN "):
                        continue
                return cmd_dict
            except json.JSONDecodeError:
                pass
        
        # Look for END! marker
        if "<END!>" in response:
            return {"END": "<END!>"}
            
        # Look for write tags
        write_match = re.search(r'<write>(.*?)</write>', response, re.DOTALL)
        if write_match:
            content = write_match.group(1).strip()
            return {"WRITE": f"<write>{content}</write>"}
        
        return None
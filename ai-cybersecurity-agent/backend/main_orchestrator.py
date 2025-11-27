import asyncio
import time
import threading
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import os
from dotenv import load_dotenv

from .agent_manager import AgentManager, AgentMode
from .ai_interface import AIInterface, MultiAgentOrchestrator
from ..utils.logger import SecurityLogger, ReportGenerator

load_dotenv()

class CybersecurityAIOrchestrator:
    def __init__(self):
        self.agent_manager = AgentManager(max_agents=10)
        self.orchestrator = MultiAgentOrchestrator(self.agent_manager)
        self.logger = SecurityLogger(log_dir=os.getenv("LOG_DIR", "./logs"))
        self.report_generator = ReportGenerator(self.logger)
        
        # Configuration
        self.target = ""
        self.target_type = ""
        self.custom_instructions = ""
        self.mode = AgentMode.NORMAL
        self.models = [
            os.getenv("MODEL_1", "meta-llama/llama-3.1-70b-instruct"),
            os.getenv("MODEL_2", "openai/gpt-4o"),
            os.getenv("MODEL_3", "google/gemini-pro"),
            os.getenv("MODEL_4", "anthropic/claude-3.5-sonnet"),
            os.getenv("MODEL_CUSTOM", "")
        ]
        
        # Runtime state
        self.is_running = False
        self.main_loop_task = None
        self.rate_limit_delay = 1.0  # seconds between API calls
        
    def configure_scan(self, target: str, target_type: str, custom_instructions: str = "", 
                      mode: str = "normal", selected_models: List[str] = None):
        """Configure the security scan parameters"""
        self.target = target
        self.target_type = target_type
        self.custom_instructions = custom_instructions
        
        # Set mode
        if mode.lower() == "stealth":
            self.mode = AgentMode.STEALTH
        elif mode.lower() == "aggressive":
            self.mode = AgentMode.AGGRESSIVE
        else:
            self.mode = AgentMode.NORMAL
            
        # Use default models if none provided
        if selected_models:
            self.models = selected_models
            
        # Log configuration
        self.logger.log_activity(0, "CONFIG", f"Scan configured for {target} ({target_type}) in {mode} mode", "INFO")
        
    def create_agents(self, num_agents: int, model_names: List[str] = None):
        """Create the specified number of agents"""
        if model_names is None:
            model_names = self.models
            
        for i in range(1, min(num_agents, 10) + 1):
            model_idx = (i - 1) % len(model_names) if len(model_names) > 0 else 0
            model_name = model_names[model_idx] if model_names else self.models[0]
            success = self.agent_manager.create_agent(i, model_name, self.mode)
            if success:
                self.logger.log_activity(i, "AGENT_CREATE", f"Created agent {i} with model {model_name}", "INFO")
            else:
                self.logger.log_activity(0, "AGENT_CREATE", f"Failed to create agent {i}", "ERROR")
    
    async def run_single_cycle(self):
        """Run a single cycle of the orchestration loop"""
        # Execute commands for all agents
        agent_results = self.agent_manager.execute_agent_commands()
        
        if agent_results:
            # Log results
            for agent_id, result in agent_results.items():
                self.logger.log_activity(agent_id, "COMMAND_RESULT", result[:200] + "..." if len(result) > 200 else result, "INFO")
            
            # Process agent responses to generate next instructions
            context = await self.orchestrator.process_agent_responses(agent_results)
            
            # Check if we have commands in the queue to assign
            if self.orchestrator.command_queue:
                next_commands = self.orchestrator.command_queue.pop(0)
                assignment_results = self.agent_manager.assign_commands(next_commands)
                self.logger.log_activity(0, "QUEUE_ASSIGN", f"Assigned commands: {assignment_results}", "INFO")
        
        # Check for any commands that need to be extracted from responses
        # This would typically be handled by the AI interface, but we'll add a placeholder
        
        # Add a small delay to prevent overwhelming the system
        await asyncio.sleep(0.1)
    
    def process_write_tags(self, content: str):
        """Process <write> tags to save content to files"""
        try:
            saved_file = self.logger.extract_write_content(content)
            self.logger.log_activity(0, "WRITE_TAG", f"Saved write content to {saved_file}", "INFO")
        except Exception as e:
            self.logger.log_activity(0, "WRITE_TAG", f"Error processing write tag: {str(e)}", "ERROR")
    
    def process_queue_command(self, command: str) -> str:
        """Process queue commands from live chat"""
        return self.orchestrator.process_queue_command(command)
    
    def start_scan(self):
        """Start the security scanning process"""
        if self.is_running:
            return "Scan is already running"
            
        self.is_running = True
        self.main_loop_task = asyncio.create_task(self.main_loop())
        return "Scan started successfully"
    
    async def main_loop(self):
        """Main orchestration loop"""
        while self.is_running:
            try:
                await self.run_single_cycle()
                
                # Add delay for rate limiting
                await asyncio.sleep(self.rate_limit_delay)
                
            except Exception as e:
                self.logger.log_activity(0, "MAIN_LOOP", f"Error in main loop: {str(e)}", "ERROR")
                break
    
    def stop_scan(self):
        """Stop the security scanning process"""
        self.is_running = False
        if self.main_loop_task:
            self.main_loop_task.cancel()
        return "Scan stopped"
    
    def get_agent_states(self) -> Dict[int, Any]:
        """Get states of all agents"""
        return self.agent_manager.get_all_agent_states()
    
    def assign_commands(self, command_dict: Dict[str, str]) -> Dict[str, str]:
        """Manually assign commands to agents"""
        results = self.agent_manager.assign_commands(command_dict)
        
        # Log the assignments
        for agent_id, result in results.items():
            self.logger.log_activity(int(agent_id), "COMMAND_ASSIGN", result, "INFO")
        
        return results
    
    def generate_final_report(self) -> str:
        """Generate a final report of the security scan"""
        all_states = self.get_agent_states()
        
        # Collect all findings from the logger
        findings = self.logger.findings
        
        # Generate report
        report_path = self.report_generator.generate_report(self.target, findings, "html")
        
        # Also save findings to text file
        findings_path = self.logger.save_findings_to_file()
        
        # Log report generation
        self.logger.log_activity(0, "REPORT", f"Generated final report: {report_path}", "INFO")
        self.logger.log_activity(0, "REPORT", f"Saved findings: {findings_path}", "INFO")
        
        return report_path

# Example usage and testing
async def main():
    """Example usage of the orchestrator"""
    orchestrator = CybersecurityAIOrchestrator()
    
    # Configure a scan
    orchestrator.configure_scan(
        target="example.com",
        target_type="domain",
        custom_instructions="Perform a comprehensive security scan focusing on open ports and web vulnerabilities",
        mode="normal"
    )
    
    # Create 3 agents
    orchestrator.create_agents(3)
    
    # Assign some example commands
    example_commands = {
        "1": "RUN nmap -sV example.com",
        "2": "RUN nikto -h example.com",
        "3": "RUN whatweb example.com"
    }
    
    results = orchestrator.assign_commands(example_commands)
    print("Command assignment results:", results)
    
    # Start the scan
    print(orchestrator.start_scan())
    
    # Let it run for a few seconds
    await asyncio.sleep(5)
    
    # Stop the scan
    print(orchestrator.stop_scan())
    
    # Generate final report
    report = orchestrator.generate_final_report()
    print(f"Report generated: {report}")

if __name__ == "__main__":
    asyncio.run(main())
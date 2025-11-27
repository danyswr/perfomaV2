# AI Cybersecurity Autonomous Agent System

A sophisticated multi-agent system for cybersecurity operations with real-time monitoring, collaboration, and advanced features.

## Features

1. **Target Input**: Support for IP, URL/domain, path inputs
2. **Target Categorization**: Help models understand input types and custom instructions
3. **Stealth Mode**: Low-profile operations to avoid detection
4. **Aggressive Mode**: Intensive scanning and testing
5. **Multiple Models**: Support for 4 OpenRouter models + 1 custom model
6. **Secure Configuration**: API keys and log directory in .env
7. **Agent Management**: Up to 10 agents with monitoring cards showing progress, execution time, and memory usage
8. **Live Chat**: Real-time communication during execution without interrupting processes
9. **Comprehensive Logging**: All activities saved with export capabilities
10. **Rate Limiting**: Built-in delays to avoid rate limits
11. **Agent Collaboration**: Inter-agent communication and shared knowledge base
12. **Advanced Monitoring**: Resource usage graphs, success/failure metrics, network traffic monitoring
13. **Real-time Resource Monitoring**: CPU, disk I/O, and network usage per agent

## Architecture

- **Backend**: Python-based with agent orchestration
- **Frontend**: Web-based dashboard for monitoring and control
- **Agents**: Autonomous cybersecurity agents with specialized capabilities
- **Utils**: Helper functions and utilities
- **Logs**: Activity logs and reports

## Command Format

Agents use special command format for execution:
- `RUN <command>` - Execute system commands through backend
- `{ "1": "RUN nikto -h example.com", "2": "RUN nmap -sV example.com" }` - Batch commands for multiple agents
- `<END!>` - Stop execution when objectives are met
- `<write>content</write>` - Save information to logs

## Live Chat Commands

- `/chat` - Real-time communication with models
- `/queue list` - List pending instructions
- `/queue rm <index>` - Remove instruction from queue
- `/queue add {...}` - Add instruction to queue
- `/queue edit <index> {...}` - Edit existing instruction

## Installation

1. Clone the repository
2. Install dependencies
3. Configure .env file with API keys
4. Run the system

## Usage

1. Configure target and options
2. Select agents and models
3. Start the operation
4. Monitor through dashboard
5. Use live chat for real-time adjustments
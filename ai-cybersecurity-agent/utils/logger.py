import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, List
import threading
from pathlib import Path

class SecurityLogger:
    def __init__(self, log_dir: str = "./logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Set up logging
        self.logger = logging.getLogger('cybersecurity_agent')
        self.logger.setLevel(logging.DEBUG)
        
        # Create file handler
        log_file = self.log_dir / f"security_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to logger
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
        
        self.findings = []
        self._lock = threading.Lock()
    
    def log_activity(self, agent_id: int, activity_type: str, message: str, severity: str = "INFO"):
        """Log an activity with timestamp and agent ID"""
        with self._lock:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "agent_id": agent_id,
                "type": activity_type,
                "message": message,
                "severity": severity
            }
            
            # Add to findings if it's a security finding
            if severity in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
                self.findings.append(log_entry)
            
            # Log to file
            if severity == "CRITICAL":
                self.logger.critical(f"[Agent {agent_id}] {activity_type}: {message}")
            elif severity == "HIGH":
                self.logger.error(f"[Agent {agent_id}] {activity_type}: {message}")
            elif severity == "MEDIUM":
                self.logger.warning(f"[Agent {agent_id}] {activity_type}: {message}")
            elif severity == "LOW":
                self.logger.info(f"[Agent {agent_id}] {activity_type}: {message}")
            else:
                self.logger.info(f"[Agent {agent_id}] {activity_type}: {message}")
    
    def save_findings_to_file(self, filename: str = None) -> str:
        """Save all findings to a text file"""
        if filename is None:
            filename = self.log_dir / f"findings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        else:
            filename = self.log_dir / filename
            
        with self._lock:
            with open(filename, 'w') as f:
                f.write("Security Findings Report\n")
                f.write("=" * 50 + "\n")
                f.write(f"Generated: {datetime.now().isoformat()}\n\n")
                
                # Sort findings by severity
                severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}
                sorted_findings = sorted(self.findings, 
                                       key=lambda x: severity_order.get(x['severity'], 5))
                
                for finding in sorted_findings:
                    f.write(f"Timestamp: {finding['timestamp']}\n")
                    f.write(f"Agent ID: {finding['agent_id']}\n")
                    f.write(f"Severity: {finding['severity']}\n")
                    f.write(f"Type: {finding['type']}\n")
                    f.write(f"Message: {finding['message']}\n")
                    f.write("-" * 30 + "\n")
        
        return str(filename)
    
    def save_raw_logs(self, filename: str = None) -> str:
        """Save raw logs to a JSON file"""
        if filename is None:
            filename = self.log_dir / f"raw_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        else:
            filename = self.log_dir / filename
            
        # This would require a custom logging handler to capture all log records
        # For now, we'll just save the findings
        with self._lock:
            log_data = {
                "timestamp": datetime.now().isoformat(),
                "findings": self.findings,
                "summary": {
                    "total_findings": len(self.findings),
                    "critical": len([f for f in self.findings if f['severity'] == 'CRITICAL']),
                    "high": len([f for f in self.findings if f['severity'] == 'HIGH']),
                    "medium": len([f for f in self.findings if f['severity'] == 'MEDIUM']),
                    "low": len([f for f in self.findings if f['severity'] == 'LOW'])
                }
            }
            
            with open(filename, 'w') as f:
                json.dump(log_data, f, indent=2)
        
        return str(filename)
    
    def extract_write_content(self, write_tag_content: str) -> str:
        """Extract and save content from <write> tags"""
        try:
            # Parse the content as key-value pairs or structured data
            # For now, save as a simple text file
            filename = self.log_dir / f"write_content_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(filename, 'w') as f:
                f.write(write_tag_content)
            
            return str(filename)
        except Exception as e:
            self.logger.error(f"Error saving write content: {str(e)}")
            return ""

class CVEProcessor:
    def __init__(self):
        self.cve_database = {}  # In a real system, this would connect to a CVE database
    
    def match_cve(self, vulnerability_description: str) -> List[Dict[str, Any]]:
        """Match vulnerability to known CVEs"""
        # This is a simplified version - in reality, this would use NLP to match against CVE database
        matched_cves = []
        
        # Example matching logic (simplified)
        if "sql injection" in vulnerability_description.lower():
            matched_cves.append({
                "cve_id": "CVE-2021-1234",
                "description": "SQL Injection vulnerability",
                "cvss_score": 9.8,
                "severity": "CRITICAL"
            })
        
        if "cross-site scripting" in vulnerability_description.lower():
            matched_cves.append({
                "cve_id": "CVE-2021-5678",
                "description": "Cross-Site Scripting vulnerability",
                "cvss_score": 6.1,
                "severity": "MEDIUM"
            })
        
        return matched_cves
    
    def calculate_cvss_score(self, vulnerability_data: Dict[str, Any]) -> float:
        """Calculate CVSS score based on vulnerability characteristics"""
        # Simplified CVSS calculation
        base_score = 5.0
        
        # Adjust based on various factors
        if vulnerability_data.get('exploitability') == 'high':
            base_score += 2.0
        elif vulnerability_data.get('exploitability') == 'medium':
            base_score += 1.0
            
        if vulnerability_data.get('impact') == 'high':
            base_score += 2.0
        elif vulnerability_data.get('impact') == 'medium':
            base_score += 1.0
            
        return min(10.0, base_score)

class ReportGenerator:
    def __init__(self, logger: SecurityLogger):
        self.logger = logger
        self.cve_processor = CVEProcessor()
    
    def generate_report(self, target: str, findings: List[Dict], format_type: str = "txt") -> str:
        """Generate a comprehensive security report"""
        if format_type.lower() == "html":
            return self._generate_html_report(target, findings)
        elif format_type.lower() == "pdf":
            # For now, we'll generate HTML and mention PDF generation
            html_report = self._generate_html_report(target, findings)
            pdf_note = "PDF generation would require additional libraries like reportlab or weasyprint"
            self.logger.log_activity(0, "REPORT", pdf_note, "INFO")
            return html_report
        else:  # txt format
            return self._generate_text_report(target, findings)
    
    def _generate_text_report(self, target: str, findings: List[Dict]) -> str:
        """Generate a text-based report"""
        report_file = self.logger.log_dir / f"report_{target.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        with open(report_file, 'w') as f:
            f.write(f"Security Assessment Report for: {target}\n")
            f.write("=" * 60 + "\n")
            f.write(f"Assessment Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Summary
            severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0}
            for finding in findings:
                severity = finding.get('severity', 'INFO')
                if severity in severity_counts:
                    severity_counts[severity] += 1
            
            f.write("Executive Summary:\n")
            f.write(f"Total Findings: {len(findings)}\n")
            for severity, count in severity_counts.items():
                if count > 0:
                    f.write(f"  {severity}: {count}\n")
            f.write("\n")
            
            # Detailed Findings
            f.write("Detailed Findings:\n")
            f.write("-" * 40 + "\n")
            
            # Sort by severity
            severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}
            sorted_findings = sorted(findings, 
                                   key=lambda x: severity_order.get(x.get('severity', 'INFO'), 5))
            
            for i, finding in enumerate(sorted_findings, 1):
                f.write(f"{i}. {finding.get('type', 'Unknown')}\n")
                f.write(f"   Severity: {finding.get('severity', 'INFO')}\n")
                f.write(f"   Agent ID: {finding.get('agent_id', 'N/A')}\n")
                f.write(f"   Timestamp: {finding.get('timestamp', 'N/A')}\n")
                f.write(f"   Description: {finding.get('message', 'No description')}\n")
                
                # Try to match CVEs
                cves = self.cve_processor.match_cve(finding.get('message', ''))
                if cves:
                    f.write(f"   Related CVEs: {', '.join([cve['cve_id'] for cve in cves])}\n")
                
                f.write("\n")
        
        return str(report_file)
    
    def _generate_html_report(self, target: str, findings: List[Dict]) -> str:
        """Generate an HTML report"""
        report_file = self.logger.log_dir / f"report_{target.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        with open(report_file, 'w') as f:
            f.write("<!DOCTYPE html>\n")
            f.write("<html>\n<head>\n")
            f.write(f"<title>Security Assessment Report for {target}</title>\n")
            f.write("<style>\n")
            f.write("body { font-family: Arial, sans-serif; margin: 20px; }\n")
            f.write(".critical { color: red; font-weight: bold; }\n")
            f.write(".high { color: orange; font-weight: bold; }\n")
            f.write(".medium { color: yellow; font-weight: bold; }\n")
            f.write(".low { color: blue; }\n")
            f.write("table { border-collapse: collapse; width: 100%; }\n")
            f.write("th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }\n")
            f.write("th { background-color: #f2f2f2; }\n")
            f.write("</style>\n")
            f.write("</head>\n<body>\n")
            
            f.write(f"<h1>Security Assessment Report for: {target}</h1>\n")
            f.write(f"<p><strong>Assessment Date:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>\n")
            
            # Summary table
            severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0}
            for finding in findings:
                severity = finding.get('severity', 'INFO')
                if severity in severity_counts:
                    severity_counts[severity] += 1
            
            f.write("<h2>Executive Summary</h2>\n")
            f.write("<table>\n")
            f.write("<tr><th>Severity</th><th>Count</th></tr>\n")
            for severity, count in severity_counts.items():
                f.write(f"<tr><td>{severity}</td><td>{count}</td></tr>\n")
            f.write("</table>\n")
            
            # Detailed findings
            f.write("<h2>Detailed Findings</h2>\n")
            f.write("<table>\n")
            f.write("<tr><th>#</th><th>Type</th><th>Severity</th><th>Agent ID</th><th>Timestamp</th><th>Description</th></tr>\n")
            
            severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}
            sorted_findings = sorted(findings, 
                                   key=lambda x: severity_order.get(x.get('severity', 'INFO'), 5))
            
            for i, finding in enumerate(sorted_findings, 1):
                severity = finding.get('severity', 'INFO')
                css_class = severity.lower()
                if severity == "CRITICAL":
                    css_class = "critical"
                elif severity == "HIGH":
                    css_class = "high"
                elif severity == "MEDIUM":
                    css_class = "medium"
                elif severity == "LOW":
                    css_class = "low"
                
                f.write(f"<tr class='{css_class}'>\n")
                f.write(f"<td>{i}</td>\n")
                f.write(f"<td>{finding.get('type', 'Unknown')}</td>\n")
                f.write(f"<td>{severity}</td>\n")
                f.write(f"<td>{finding.get('agent_id', 'N/A')}</td>\n")
                f.write(f"<td>{finding.get('timestamp', 'N/A')}</td>\n")
                f.write(f"<td>{finding.get('message', 'No description')}</td>\n")
                f.write("</tr>\n")
            
            f.write("</table>\n")
            f.write("</body>\n</html>\n")
        
        return str(report_file)
"""
Main CLI interface for the AI Sales Agent
"""
import sys
import argparse
import logging
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from datetime import datetime

from agent.core import SalesAgent
from models import Lead, LeadSource, LeadStatus
from database import db_manager
from config import settings
from pipeline.state_machine import PipelineStateMachine
from pipeline.workflows import WorkflowEngine

# Setup logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Rich console for beautiful CLI output
console = Console()


def initialize_database():
    """Initialize database tables"""
    console.print("[bold blue]Initializing database...[/bold blue]")
    try:
        db_manager.create_tables()
        console.print("[bold green]✓ Database initialized successfully[/bold green]")
    except Exception as e:
        console.print(f"[bold red]✗ Database initialization failed: {e}[/bold red]")
        sys.exit(1)


def add_lead_interactive():
    """Interactive lead creation"""
    console.print(Panel.fit("Add New Lead", style="bold blue"))
    
    email = Prompt.ask("Email address", default="john@example.com")
    first_name = Prompt.ask("First name")
    last_name = Prompt.ask("Last name")
    company = Prompt.ask("Company", default="")
    title = Prompt.ask("Title", default="")
    
    lead = Lead(
        email=email,
        first_name=first_name,
        last_name=last_name,
        company=company if company else None,
        title=title if title else None,
        source=LeadSource.MANUAL,
        status=LeadStatus.NEW
    )
    
    return lead


def display_pipeline_status(agent: SalesAgent):
    """Display pipeline status"""
    status = agent.get_pipeline_status()
    
    console.print("\n[bold blue]Pipeline Status[/bold blue]")
    
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Stage", style="cyan")
    table.add_column("Count", justify="right", style="green")
    
    for stage, count in status.get('by_stage', {}).items():
        table.add_row(stage, str(count))
    
    table.add_row("", "", style="dim")
    table.add_row("TOTAL", str(status.get('total_leads', 0)), style="bold")
    
    console.print(table)


def display_pipeline_health(state_machine: PipelineStateMachine):
    """Display pipeline health metrics"""
    health = state_machine.get_pipeline_health()
    
    console.print("\n[bold blue]Pipeline Health[/bold blue]")
    
    metrics_table = Table(show_header=False)
    metrics_table.add_column("Metric", style="cyan")
    metrics_table.add_column("Value", style="green")
    
    metrics_table.add_row("Active Leads", str(health.get('total_active_leads', 0)))
    metrics_table.add_row("Stuck Leads", str(health.get('stuck_leads', 0)))
    metrics_table.add_row("Hot Leads", str(health.get('hot_leads', 0)))
    metrics_table.add_row("Avg Conversion Prob", f"{health.get('average_conversion_probability', 0):.1%}")
    metrics_table.add_row("Avg Days to Close", f"{health.get('average_days_to_close', 0):.1f} days")
    
    console.print(metrics_table)


def process_lead_command(agent: SalesAgent, lead_email: str):
    """Process a specific lead"""
    console.print(f"\n[bold blue]Processing lead: {lead_email}[/bold blue]")
    
    # Create or get lead
    # For demo, create a sample lead
    lead = Lead(
        email=lead_email,
        first_name=lead_email.split('@')[0].capitalize(),
        last_name="Demo",
        company="Demo Company",
        source=LeadSource.MANUAL
    )
    
    with console.status("[bold green]Agent is working..."):
        result = agent.process_lead(lead)
    
    if result['success']:
        console.print(f"[bold green]✓ Lead processed successfully[/bold green]")
        console.print(f"Stage: {result['stage']}")
        console.print(f"Action: {result['action']}")
        
        if result.get('requires_approval'):
            console.print("[bold yellow]⚠ Action requires human approval[/bold yellow]")
    else:
        console.print(f"[bold red]✗ Error: {result.get('error')}[/bold red]")


def chat_with_agent(agent: SalesAgent):
    """Interactive chat with the agent"""
    console.print(Panel.fit("Chat with AI Sales Agent", style="bold blue"))
    console.print("Type 'exit' to quit\n")
    
    while True:
        try:
            user_input = Prompt.ask("[bold cyan]You[/bold cyan]")
            
            if user_input.lower() in ['exit', 'quit', 'q']:
                break
            
            # For now, just echo - in production, integrate with agent
            response = f"Agent: I understand you said '{user_input}'. How can I help with sales?"
            console.print(f"[bold green]Agent[/bold green]: {response}\n")
            
        except KeyboardInterrupt:
            break
    
    console.print("\n[bold blue]Goodbye![/bold blue]")


def run_workflows(workflow_engine: WorkflowEngine):
    """Run automated workflows"""
    console.print("\n[bold blue]Running automated workflows...[/bold blue]")
    
    with console.status("[bold green]Executing workflows..."):
        results = workflow_engine.execute_daily_workflows()
    
    console.print(f"\n[bold green]✓ Workflows completed[/bold green]")
    
    for workflow in results.get('workflows_executed', []):
        workflow_name = workflow.get('workflow', 'Unknown')
        count = workflow.get('count', 0)
        console.print(f"  • {workflow_name}: {count} items processed")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(description="AI Sales Agent - Full Pipeline Automation")
    parser.add_argument('--init-db', action='store_true', help='Initialize database')
    parser.add_argument('--add-lead', action='store_true', help='Add a new lead interactively')
    parser.add_argument('--lead-email', type=str, help='Process specific lead by email')
    parser.add_argument('--status', action='store_true', help='Show pipeline status')
    parser.add_argument('--health', action='store_true', help='Show pipeline health')
    parser.add_argument('--chat', action='store_true', help='Chat with the agent')
    parser.add_argument('--workflows', action='store_true', help='Run automated workflows')
    parser.add_argument('--mode', choices=['autonomous', 'human_in_loop'], help='Agent mode')
    
    args = parser.parse_args()
    
    # Print banner
    console.print(Panel.fit(
        f"[bold blue]AI Sales Agent[/bold blue]\n"
        f"Full Pipeline Automation System\n"
        f"Mode: {settings.agent_mode}",
        border_style="blue"
    ))
    
    # Override mode if specified
    if args.mode:
        settings.agent_mode = args.mode
        console.print(f"[bold yellow]Mode set to: {args.mode}[/bold yellow]\n")
    
    # Initialize database if requested
    if args.init_db:
        initialize_database()
        return
    
    # Initialize components
    try:
        agent = SalesAgent()
        state_machine = PipelineStateMachine()
        workflow_engine = WorkflowEngine()
    except Exception as e:
        console.print(f"[bold red]Error initializing components: {e}[/bold red]")
        console.print("[yellow]Try running with --init-db first[/yellow]")
        sys.exit(1)
    
    # Handle commands
    if args.add_lead:
        lead = add_lead_interactive()
        process_lead_command(agent, lead.email)
    
    elif args.lead_email:
        process_lead_command(agent, args.lead_email)
    
    elif args.status:
        display_pipeline_status(agent)
    
    elif args.health:
        display_pipeline_health(state_machine)
    
    elif args.chat:
        chat_with_agent(agent)
    
    elif args.workflows:
        run_workflows(workflow_engine)
    
    else:
        # Default: Show status and menu
        display_pipeline_status(agent)
        
        console.print("\n[bold cyan]Available Commands:[/bold cyan]")
        console.print("  --add-lead          Add a new lead")
        console.print("  --lead-email EMAIL  Process specific lead")
        console.print("  --status            Show pipeline status")
        console.print("  --health            Show pipeline health")
        console.print("  --workflows         Run automated workflows")
        console.print("  --chat              Chat with agent")
        console.print("  --init-db           Initialize database")
        console.print("\nRun with -h for full help")


if __name__ == "__main__":
    main()


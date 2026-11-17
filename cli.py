"""AXION Command-Line Interface (CLI).

Unified CLI tool for launching the deception gateway, monitoring the live threat dashboard,
and generating standalone Canary Honeytokens.
"""

import sys
import typer
import uvicorn
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from canary import generate_canary_key, init_canary_db
from config import SERVER_NAME, SERVER_PERSONA

app = typer.Typer(
    name="axion",
    help="AXION: Autonomous AI Honeynet & Generative Cyber Deception Framework",
    add_completion=False
)
console = Console()

BANNER = """[bold cyan]
   █████╗ ██╗  ██╗██╗ ██████╗ ███╗   ██╗
  ██╔══██╗╚██╗██╔╝██║██╔═══██╗████╗  ██║
  ███████║ ╚███╔╝ ██║██║   ██║██╔██╗ ██║
  ██╔══██║ ██╔██╗ ██║██║   ██║██║╚██╗██║
  ██║  ██║██╔╝ ██╗██║╚██████╔╝██║ ╚████║
  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝ ╚═════╝ ╚═╝  ╚═══╝[/bold cyan]
  [dim]Autonomous AI Honeynet & Generative Cyber Deception Platform[/dim]
"""


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    if ctx.invoked_subcommand is None:
        console.print(BANNER)
        console.print("[yellow]Use 'python cli.py --help' to view available commands.[/yellow]")


@app.command()
def start(
    port: int = typer.Option(8000, "--port", "-p", help="Port to run the standalone honeypot on"),
    host: str = typer.Option("0.0.0.0", "--host", "-h", help="Host address to bind to"),
    reload: bool = typer.Option(False, "--reload", "-r", help="Enable hot reload for development")
):
    """Launch the AXION standalone deception gateway node."""
    console.print(BANNER)
    console.print(f"[bold green]Starting AXION Deception Node on {host}:{port}...[/bold green]")
    console.print(f"[cyan]Active Persona:[/cyan] {SERVER_NAME} ({SERVER_PERSONA})")
    uvicorn.run("gateway:app", host=host, port=port, reload=reload)


@app.command()
def dashboard():
    """Launch the live terminal threat intelligence dashboard."""
    console.print(BANNER)
    from dashboard import generate_dashboard, Live
    import time

    console.print("[bold cyan]Connecting to AXION Threat Intelligence Vault...[/bold cyan]\n")
    with Live(generate_dashboard(), refresh_per_second=1, console=console) as live:
        try:
            while True:
                live.update(generate_dashboard())
                time.sleep(1)
        except KeyboardInterrupt:
            console.print("\n[yellow]Dashboard stopped.[/yellow]")


@app.command()
def token(
    token_type: str = typer.Argument(..., help="Token type: AWS_KEY, GITHUB_TOKEN, STRIPE_KEY, OPENAI_KEY, JWT_SECRET"),
    label: str = typer.Option("manual_seed", "--label", "-l", help="Where you plan to plant this key (e.g. github_readme, env_example)")
):
    """Generate an authentic Canary Honeytoken to plant in GitHub, docs, or databases."""
    init_canary_db()
    t_type = token_type.upper()
    valid_types = ["AWS_KEY", "GITHUB_TOKEN", "STRIPE_KEY", "OPENAI_KEY", "JWT_SECRET"]

    if t_type not in valid_types:
        console.print(f"[bold red]Invalid token type.[/bold red] Choose from: {', '.join(valid_types)}")
        raise typer.Exit(code=1)

    key = generate_canary_key(attacker_ip="unseeded", path=label, token_type=t_type)

    table = Table(title="[bold yellow]🎯 Deployed Canary Honeytoken[/bold yellow]", border_style="cyan")
    table.add_column("Property", style="bold white")
    table.add_column("Value", style="bold green")

    table.add_row("Token Type", t_type)
    table.add_row("Decoy Token", f"[bold red]{key}[/bold red]")
    table.add_row("Tracking Label", label)
    table.add_row("Database Status", "Saved in honeytokens.db (Armed)")

    console.print(table)
    console.print("\n[dim]Tip: Copy this key and leave it in a public .env.example, GitHub commit, or test DB.[/dim]")


if __name__ == "__main__":
    app()

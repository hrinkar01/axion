# dashboard.py
import sqlite3
import time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.live import Live

console = Console()
DB_NAME = "honeytokens.db"

def fetch_tokens():
    """Fetches all deployed honeytokens from SQLite."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT id, token_type, token, attacker_ip, created_at FROM honeytokens ORDER BY id DESC LIMIT 10")
        rows = cursor.fetchall()
        conn.close()
        return rows
    except Exception:
        return []

def generate_dashboard():
    """Creates a styled Rich UI table of trapped attackers and canary tokens."""
    tokens = fetch_tokens()
    
    # 1. Main Honeytokens Table
    table = Table(title="[bold yellow]🛡️ AXION DEPLOYED CANARY HONEYTOKENS[/bold yellow]", border_style="cyan")
    table.add_column("ID", style="dim", width=4)
    table.add_column("Type", style="bold cyan", width=16)
    table.add_column("Canary Token (Trap)", style="bold red", width=34)
    table.add_column("Attacker IP", style="bold green", width=16)
    table.add_column("Timestamp", style="white")

    for row in tokens:
        table.add_row(
            str(row[0]),
            row[1],
            row[2],
            row[3],
            row[4].split(".")[0].replace("T", " ")
        )

    # 2. Status Banner
    banner_text = (
        f"[bold green]● GATEWAY ACTIVE[/bold green] | "
        f"Port: [cyan]8000[/cyan] | "
        f"Total Seeded Tokens: [bold yellow]{len(tokens)}[/bold yellow] | "
        f"Tarpit Delay: [bold magenta]1.0s/line[/bold magenta]"
    )
    
    return Panel(table, title=banner_text, border_style="blue")

if __name__ == "__main__":
    console.print("[bold cyan]Starting AXION Threat Monitor... (Press Ctrl+C to exit)[/bold cyan]")
    with Live(generate_dashboard(), refresh_per_second=1, console=console) as live:
        while True:
            live.update(generate_dashboard())
            time.sleep(1)
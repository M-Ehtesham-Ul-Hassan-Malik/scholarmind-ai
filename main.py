import asyncio
from dotenv import load_dotenv
import os
from rich.console import Console
from rich.prompt import Prompt
from coordinator import ResearchCoordinator

# Load environment variables from .env file
load_dotenv()

# Initialize the console for rich output
console = Console()

async def main() -> None:
    console.print("[bold cyan]ScholarMind - Your Agentic Research Partner[/bold cyan] ", justify="center")
    console.print("This tool perform in-depth research on any topic using AI Agents", justify="center")

# Get user input for the research topic
    query = Prompt.ask("\n[bold]Enter what would you like to research?[/bold]")
    console.print(f"\n[bold green]You:[/bold green] {query}\n")

    if not query.strip():
        console.print("[bold red]Error:[/bold red] Query cannot be empty.")
        return

    research_coordinator = ResearchCoordinator(query)
    report = await research_coordinator.research()
    # print(report)
    
if __name__ == "__main__":
    asyncio.run(main())
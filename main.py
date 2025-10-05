import asyncio
from dotenv import load_dotenv
import os
from rich.console import Console
from rich.prompt import Prompt

# Load environment variables from .env file
load_dotenv()

# Initialize the console for rich output
console = Console()

async def main() -> None:
    console.print("[bold cyan]Deep Research Tool[/bold cyan] - Console Edition", justify="center")
    console.print("This tool perform in-depth research on any topic using AI Agents", justify="center")

    



if __name__ == "__main__":
    asyncio.run(main())
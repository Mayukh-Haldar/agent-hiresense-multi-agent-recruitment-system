from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.json import JSON

console = Console()


def print_markdown_report(markdown_text: str):
    console.print(
        Panel(Markdown(markdown_text),
              title="[bold green]Final Recruiter Report[/bold green]", border_style="green")
    )


def print_json_report(json_obj: dict):
    console.print(
        Panel(JSON.from_data(json_obj),
              title="[bold yellow]Final Shortlist JSON[/bold yellow]", border_style="yellow")
    )

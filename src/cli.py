import os
import sys
import json
import subprocess
from typing import Optional

import click
from dotenv import load_dotenv

from src.graph import build_graph

# Load .env if present
load_dotenv()


def _env_copy() -> dict:
    env = os.environ.copy()
    return env


def _spawn_mcp(module: str, host_env: str, port_env: str):
    env = _env_copy()
    host = env.get(host_env, "127.0.0.1")
    port = env.get(port_env, "8765")
    return subprocess.Popen([sys.executable, "-m", module], env=env)


@click.group()
def cli():
    pass


@cli.command()
def run_ct_mcp():
    """Run ClinicalTrials MCP server."""
    from src.mcp import clinicaltrials_mcp  # noqa: F401  triggers app.run in __main__


@cli.command()
def run_tavily_mcp():
    """Run Tavily MCP server."""
    from src.mcp import tavily_mcp  # noqa: F401


@cli.command()
@click.option("--text", required=False, help="Free-form user text input")
@click.option("--symptom", required=False, help="Main symptom, e.g., 'joint pain'")
@click.option("--treated/--not-treated", "treatment_completed", default=None, help="Whether antibiotics completed")
@click.option("--start-mcp/--no-start-mcp", default=True, help="Auto-start MCP ClinicalTrials server")
def run(text: Optional[str], symptom: Optional[str], treatment_completed: Optional[bool], start_mcp: bool):
    """Run the LymeLink agent pipeline end-to-end."""
    # Default to direct HTTP in CLI for simplicity unless user overrides
    os.environ.setdefault("USE_DIRECT_CT", "1")

    procs = []
    try:
        if start_mcp and os.environ.get("USE_DIRECT_CT") != "1":
            procs.append(_spawn_mcp("src.mcp.clinicaltrials_mcp", "MCP_CT_HOST", "MCP_CT_PORT"))
        graph = build_graph()
        state = {
            "user_text": text or "",
            "main_symptom": symptom,
            "treatment_completed": treatment_completed,
        }
        result = graph.invoke(state)
        click.echo(json.dumps(result, indent=2))
    finally:
        for p in procs:
            try:
                p.terminate()
            except Exception:
                pass


if __name__ == "__main__":
    cli()

from __future__ import annotations

import subprocess

import typer

app = typer.Typer(no_args_is_help=True, add_completion=False, help="Generate SDKs from OpenAPI.")




def _parse_bool(val: str | bool | None, default: bool = True) -> bool:
    if isinstance(val, bool):
        return val
    if val is None:
        return default
    s = str(val).strip().lower()
    if s in {"1", "true", "yes", "y"}:
        return True
    if s in {"0", "false", "no", "n"}:
        return False
    return default


@app.command("ts")
def sdk_ts(
    openapi: str = typer.Argument(..., help="Path to OpenAPI JSON"),
    outdir: str = typer.Option("sdk-ts", help="Output directory"),
    dry_run: str = typer.Option("true", help="Print commands instead of running (true/false)"),
):
    """Generate a TypeScript SDK (openapi-typescript-codegen as default)."""
    pass


@app.command("py")
def sdk_py(
    openapi: str = typer.Argument(..., help="Path to OpenAPI JSON"),
    outdir: str = typer.Option("sdk-py", help="Output directory"),
    package_name: str = typer.Option("client_sdk", help="Python package name"),
    dry_run: str = typer.Option("true", help="Print commands instead of running (true/false)"),
):
    """Generate a Python SDK via openapi-generator-cli with "python" generator."""
    pass


@app.command("postman")
def sdk_postman(
    openapi: str = typer.Argument(..., help="Path to OpenAPI JSON"),
    out: str = typer.Option("postman_collection.json", help="Output Postman collection"),
    dry_run: str = typer.Option("true", help="Print commands instead of running (true/false)"),
):
    """Convert OpenAPI to a Postman collection via openapi-to-postmanv2."""
    pass


def register(root: typer.Typer):
    root.add_typer(app, name="sdk")

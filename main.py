#!/usr/bin/env python3
"""
recognize_image_text — High-accuracy multilingual OCR tool

Engines:
  easyocr  — Open source, 80+ languages, no API key needed
  google   — Google Cloud Vision, 100+ languages, best accuracy for docs
  claude   — Claude Vision, excellent for complex/mixed layouts & handwriting
"""
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def run_easyocr(image_path: str, languages: list[str], detail: bool) -> str:
    from ocr.easyocr_engine import extract_text
    with console.status("[bold cyan]EasyOCR running..."):
        return extract_text(image_path, languages=languages, detail=detail)


def run_google(image_path: str) -> str:
    from ocr.google_vision_engine import extract_text
    with console.status("[bold cyan]Calling Google Cloud Vision..."):
        return extract_text(image_path)


def run_claude(image_path: str, prompt: str) -> str:
    from ocr.claude_engine import extract_text
    with console.status("[bold cyan]Calling Claude Vision..."):
        return extract_text(image_path, prompt=prompt or None)


@click.command()
@click.argument("image", type=click.Path(exists=True))
@click.option(
    "--engine", "-e",
    type=click.Choice(["easyocr", "google", "claude"], case_sensitive=False),
    default="easyocr",
    show_default=True,
    help="OCR engine to use.",
)
@click.option(
    "--lang", "-l",
    multiple=True,
    default=["en"],
    show_default=True,
    help="Language code(s) for EasyOCR (e.g. -l tr -l en). Ignored for google/claude.",
)
@click.option(
    "--output", "-o",
    type=click.Path(),
    default=None,
    help="Save extracted text to this file.",
)
@click.option(
    "--detail", "-d",
    is_flag=True,
    default=False,
    help="EasyOCR only: show bounding boxes and confidence scores.",
)
@click.option(
    "--prompt", "-p",
    default=None,
    help="Claude only: custom extraction prompt.",
)
@click.option(
    "--compare",
    is_flag=True,
    default=False,
    help="Run all available engines and compare results side by side.",
)
def main(image, engine, lang, output, detail, prompt, compare):
    """Extract text from IMAGE using high-accuracy OCR."""

    image_path = str(Path(image).resolve())
    results = {}

    if compare:
        engines_to_run = ["easyocr", "google", "claude"]
        console.print(f"\n[bold]Comparing all engines on:[/bold] {image_path}\n")
    else:
        engines_to_run = [engine]

    for eng in engines_to_run:
        try:
            if eng == "easyocr":
                text = run_easyocr(image_path, list(lang), detail)
            elif eng == "google":
                text = run_google(image_path)
            elif eng == "claude":
                text = run_claude(image_path, prompt)

            if detail and eng == "easyocr":
                console.print(Panel(str(text), title="[bold green]EasyOCR — Detail Mode", expand=False))
            else:
                results[eng] = str(text)

        except EnvironmentError as e:
            console.print(f"[yellow]⚠ {eng}: {e}[/yellow]")
            results[eng] = None
        except Exception as e:
            console.print(f"[red]✗ {eng} failed: {e}[/red]")
            results[eng] = None

    # Display results
    for eng, text in results.items():
        if text is None:
            continue
        title = {
            "easyocr": "[bold green]EasyOCR",
            "google": "[bold blue]Google Cloud Vision",
            "claude": "[bold magenta]Claude Vision",
        }.get(eng, eng)

        console.print(Panel(text or "[dim](no text detected)[/dim]", title=title, expand=False))

    # Save to file (use last successful result if compare mode)
    if output:
        last_text = next((t for t in reversed(list(results.values())) if t), None)
        if last_text:
            Path(output).write_text(last_text, encoding="utf-8")
            console.print(f"\n[green]✓ Saved to {output}[/green]")

    # Return exit code 1 if all engines failed
    if results and all(v is None for v in results.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()

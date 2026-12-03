"""Run the research pipeline from the terminal.

Usage:
    uv run main.py "solid-state batteries"
    uv run main.py            # prompts for a topic
"""

import argparse

from src.pipelines.pipelines import run_research_pipeline


def main():
    parser = argparse.ArgumentParser(description="Run the multi-agent research pipeline on a topic.")
    parser.add_argument("topic", nargs="*", help="Topic to research (quotes optional)")
    args = parser.parse_args()

    topic = " ".join(args.topic).strip() or input("Research topic: ").strip()
    if not topic:
        parser.error("a topic is required")

    run_research_pipeline(topic)


if __name__ == "__main__":
    main()

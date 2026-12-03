# 🔬 Multi-Agent Research

Give it a topic and four cooperating AI agents research it for you. They search the web, read the best source, write a structured report and then critique it.

Built with [LangChain](https://www.langchain.com/), [Claude](https://www.anthropic.com/claude) and [Tavily](https://tavily.com/). You can run it from a [Streamlit](https://streamlit.io/) web UI or the command line.

---

## ✨ Features

- **Four specialised agents:** search, reader, writer and critic, run as one pipeline.
- **Live web research:** search through Tavily and page scraping with BeautifulSoup.
- **Structured reports:** an introduction, key findings, a conclusion and a list of sources.
- **Built-in review:** the critic scores the report out of 10, with strengths and areas to improve.
- **Streamlit UI:** watch each agent's progress live, read each agent's output in its own tab and download the report as Markdown.
- **CLI:** run the whole pipeline from your terminal.

## 🧰 Tech stack

| Area | Technology |
|---|---|
| Language | Python 3.13 |
| Agent framework | [LangChain](https://python.langchain.com/) (`create_agent`, LCEL chains) |
| LLM | Anthropic Claude (`claude-sonnet-4-6`) via `langchain-anthropic` |
| Web search | [Tavily](https://tavily.com/) |
| Scraping | [Requests](https://requests.readthedocs.io/), [Beautiful Soup 4](https://www.crummy.com/software/BeautifulSoup/), [lxml](https://lxml.de/) |
| UI | [Streamlit](https://streamlit.io/) |
| Config | [python-dotenv](https://github.com/theskumar/python-dotenv) |
| Terminal output | [Rich](https://github.com/Textualize/rich) |
| Package manager | [uv](https://docs.astral.sh/uv/) |

## 🏗️ Architecture

The pipeline runs four agents in sequence. Each one's output becomes the next one's input.

```mermaid
flowchart LR
    T([Topic]) --> S

    subgraph Pipeline["run_research_pipeline()"]
        S["🔎 Search agent<br/><i>tool: web_search</i>"]
        R["📄 Reader agent<br/><i>tool: scrape_url</i>"]
        W["✍️ Writer chain"]
        C["🧐 Critic chain"]
        S -- search results --> R
        R -- scraped content --> W
        S -- search results --> W
        W -- report --> C
    end

    S <-.-> TV[(Tavily API)]
    R <-.-> WEB[(Web pages)]
    C --> O([Report + review])
```

| Step | Component | Type | What it does |
|---|---|---|---|
| 1 | **Search agent** | Tool-calling agent | Uses `web_search` (Tavily) to find recent, reliable sources on the topic |
| 2 | **Reader agent** | Tool-calling agent | Picks the most relevant URL and reads it with `scrape_url` (BeautifulSoup) |
| 3 | **Writer** | Prompt → LLM chain | Combines the search results and scraped content into a structured report |
| 4 | **Critic** | Prompt → LLM chain | Scores the report out of 10 and lists its strengths and areas to improve |

The search and reader steps are **agents**: the LLM decides when and how to call their tools. The writer and critic are plain **chains**: one prompt and one LLM call each.

`run_research_pipeline(topic, on_step=None)` returns a dict containing every step's output. Its optional `on_step` callback reports when each step starts and finishes, which is how the Streamlit UI shows live progress.

### Project structure

```
.
├── app.py                  # Streamlit UI
├── main.py                 # CLI entry point
├── src/
│   ├── tools/tools.py      # web_search (Tavily) and scrape_url (BeautifulSoup) tools
│   ├── agents/agents.py    # LLM setup, search/reader agents, writer/critic chains
│   └── pipelines/pipelines.py  # run_research_pipeline: runs the four steps in order
├── .env.example            # Template for the API keys
└── pyproject.toml          # Dependencies
```

## 🚀 Getting started

### Prerequisites

- Python **3.13+**
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (recommended), or `pip`
- An [Anthropic API key](https://console.anthropic.com/)
- A [Tavily API key](https://app.tavily.com/) (the free tier works)

### Installation

```bash
git clone https://github.com/gulatigautam/Multi-Agent-Research.git
cd Multi-Agent-Research
uv sync
```

<details>
<summary>Using pip instead of uv</summary>

```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -e .
```

</details>

### Configuration

Copy the example environment file and add your keys:

```bash
cp .env.example .env
```

```env
ANTHROPIC_API_KEY=your-anthropic-api-key
TAVILY_API_KEY=your-tavily-api-key
```

## 💻 Usage

### Web UI

```bash
uv run streamlit run app.py
```

Open http://localhost:8501, type a topic and click **Run research**. Each agent's row updates as it works. When the run finishes, you get the critic's score, a tab with each agent's full output and a button to download the report.

### Command line

```bash
uv run main.py "solid-state batteries"
```

If you leave out the topic, the CLI asks you for one. Each agent's output is printed as it finishes.

### Use it as a library

```python
from src.pipelines.pipelines import run_research_pipeline

result = run_research_pipeline("quantum computing")
print(result["report"])
print(result["final feedback"])
```

A full run usually takes **2–5 minutes** and makes several Claude and Tavily API calls.

## ⚠️ Limitations

- The reader agent scrapes **one** source, so reports lean heavily on that page.
- Pages that build their content with JavaScript can't be scraped. Some sites also block automated requests, for example with HTTP 429.
- Report quality depends on the search results. Check important facts against the cited sources.

## 🤝 Contributing

Contributions are welcome!

1. Fork the repo and create a branch: `git checkout -b feature/my-change`
2. Make your changes and test them with both the UI and the CLI
3. Open a pull request that describes what changed and why

Some ideas: scrape several sources, add a revision loop that rewrites the report based on the critic's review, stream LLM output into the UI, or add tests.

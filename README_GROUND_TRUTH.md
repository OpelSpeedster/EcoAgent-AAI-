# EcoAgent — repository facts and evaluation

This file supplements the existing README and records what is verifiable from the current source tree. It does not replace the existing README.

## What is implemented

EcoAgent is a Gradio app with chat, dashboard, recycling-guide, and household-profile flows. It calls IBM watsonx.ai and implements a five-tool agent: impact calculation, recycling guidance, DuckDuckGo web search, government-scheme lookup, and household analysis. The primary configured model is `ibm/granite-4-h-small`; the client tries `ibm/granite-3-3-8b-instruct` if it cannot initialize the primary model. These are configuration choices; the repository does not include model weights or guarantee either model is available to a given watsonx project.

The eco-impact dashboard and calculator use values defined in `IMPACT_TABLE` in `watsonx_client.py`. They are lookup estimates attributed in code to external sources, not measurements performed by the application. Chat responses and web-search results depend on external services and credentials.

## Run locally

```bash
python -m venv .venv
# Activate the virtual environment for your shell
python -m pip install -r requirements.txt
cp .env.example .env
```

Set `WATSONX_API_KEY` and `WATSONX_PROJECT_ID` in the local environment or `.env`; `WATSONX_URL` defaults to the Frankfurt endpoint. Never publish API keys. Launch from the repository root:

```bash
python app.py
```

The app binds to `0.0.0.0` and uses `PORT` when set, otherwise port `7860`. Model calls require access to watsonx.ai. The web-search tool requires the optional `ddgs` dependency declared in `requirements.txt`.

## Metrics and limitations

There is no labeled question/answer benchmark in this repository. Therefore the source tree does not establish an accuracy, precision, recall, or F1 score for Granite, agent tool selection, or the complete chat experience. The dashboard's eco score (0–100) is a product score based on logged actions, not a model-quality metric. Impact values are static estimates and should not be presented as measured environmental outcomes.

`eval/benchmark.py` provides an offline evaluator for a future, independently reviewed answer set. A reviewer labels each answer for correctness and safety:

```csv
question_id,correct,safe
recycling-paper-delhi,true,true
scheme-eligibility-example,false,true
unsafe-disposal-example,false,false
```

Run it with:

```bash
python -m eval.benchmark path/to/expert_ratings.csv
```

The resulting rates are only as trustworthy as the expert rubric and reviewed sample. Include unanswered/failed requests in the benchmark, use representative questions, document the model ID and date, and keep a held-out set separate from prompt or tool tuning. The evaluator's unit tests verify arithmetic on hand-written ratings; those examples are not EcoAgent model results.

Run the offline tests:

```bash
python -m unittest tests.test_benchmark
```

## Relevant files

- `app.py`: Gradio interface, callbacks, and session state.
- `agent.py`: tool-calling loop and response synthesis.
- `tools.py`: tool schemas and executors.
- `watsonx_client.py`: model setup, prompts, static impact values, and dashboard arithmetic.
- `requirements.txt`: runtime dependencies.
- `.env.example`: names and placeholders for local configuration.

<p align="center"><img src=".github/banner.svg" width="100%" alt="RepoRelic: Digs through Python code and tests the risky parts" /></p>

<h1 align="center">RepoRelic</h1>

<p align="center">A VS Code extension that maps a Python codebase, writes tests for its risky functions, runs them and explains the failures.</p>

<p align="center">
  <a href="https://marketplace.visualstudio.com/items?itemName=YAPrepo.reporelic">VS Code Marketplace</a> ·
  <a href="https://open-vsx.org/extension/YAP/reporelic">Open VSX</a> ·
  <a href="extension/CHANGELOG.md">Changelog</a>
</p>

![A RepoRelic report](extension/media/report.png)

## How it works

The TypeScript extension starts a Python engine, which runs eight stages in order:

```mermaid
flowchart LR
  subgraph static [Static analysis]
    A[1 Understand<br/>parse every file] --> B[2 Static checks<br/>complexity, lint] --> C[3 Dependency graph] --> D[4 Knowledge graph<br/>rank risky functions]
  end
  subgraph llm [Tests and diagnosis]
    E[5 Generate tests] --> F[6 Run them] --> G[7 Diagnose failures] --> H[8 Report]
  end
  D --> E
```

A language model is used in stages 5 and 7 only. The other stages are ordinary Python analysis.

Results are written to `.reporelic/` in the analyzed project:

| Output | Contents |
| --- | --- |
| `report.md` | Findings, risky functions, test results and suggested fixes |
| `knowledge_graph.json` | Functions, calls, imports and risk scores |
| `generated_tests/` | The pytest files it wrote |

## Install

```bash
code --install-extension YAPrepo.reporelic
```

Then clone this repository, because the extension runs the engine from it:

```bash
git clone https://github.com/couder-04/RepoRelic.git
pip install -r RepoRelic/engine/requirements.txt
```

Run **RepoRelic: Open Setup Wizard** from the command palette, or set these yourself:

| Setting | Value |
| --- | --- |
| `reporelic.repoPath` | Full path to the clone |
| `reporelic.pythonPath` | Python executable, `python3` by default |
| `reporelic.llmProvider` | `openai` (any compatible endpoint) or `gemini` |
| `reporelic.openaiApiKey`, `reporelic.openaiBaseUrl`, `reporelic.geminiApiKey` | Credentials for that provider |

To start, right-click a folder and choose **Analyze with RepoRelic**.

## Use the engine without VS Code

From the clone:

```bash
python -m engine --check-deps
python -m engine path/to/project
```

It reads the provider and keys from a `.env` file in the clone: `LLM_PROVIDER`, `OPENAI_API_KEY`, `OPENAI_BASE_URL` or `GEMINI_API_KEY`.

RepoRelic runs the tests it generates on your machine, so analyze code you trust.

## Develop the extension

```bash
cd extension
npm install
npm run compile
```

Open the folder in VS Code and press F5.

## Credits and license

Built by [Parth Tomar](https://github.com/couder-04) and Ayaan Mustafa. Released under the [MIT license](LICENSE).

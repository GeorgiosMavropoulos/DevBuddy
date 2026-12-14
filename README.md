# DevBuddy 🧑‍💻 (In-progress)


### A command-line (till now) coding agent that writes code, documentation and tests for you.
### Final goal is to create a UI so simple vibe coders can use it.
### Your AI-powered multi-agent companion for understanding codebases.
DevBuddy takes a software task in plain language, for example *"write a Pacman game trained with Q-learning"*, and uses Google Gemini to turn it into working code. 
The model does not just print code: it calls a **tool** that creates the source file on disk. Separate agents can then document the code and write unit tests for it.

**Status: in progress.** The code generation, documentation and test-writing agents work end to end. The document ingestion and vector search layer (RAG) is built and tested, but not yet connected to the agents.
It combines **Retrieval-Augmented Generation (RAG)**, multi-agent orchestration, conversational memory, and evaluation workflows to provide context-aware assistance based on project documentation and source files.

Instead of relying entirely on an LLM's general knowledge, DevBuddy retrieves relevant information from uploaded project files and coordinates specialized AI agents to analyze code, investigate errors, and generate grounded responses.

The goal is simple: make working with unfamiliar codebases less overwhelming through intelligent retrieval, collaborative AI agents, and measurable response quality.

---

## ✨ What it does

- **Code Generator agent** writes code for your task in the language you ask for (It picks a language for you if you do not say).

- **Documentation Writer agent** reads the generated code and writes concise documentation.

- **Test Writer agent** writes unit tests for the generated code.

- **Full pipeline** runs all three in order: code → documentation → tests.

- **Interactive CLI** where you type a task, pick an agent and see the output.

- **Context-aware conversations** — Ask questions about your project and receive answers grounded in its documentation.

- **Document ingestion** — Upload and process files such as PDF, Markdown, TXT, DOCX, and source code files.

- **Semantic search** — Find relevant information using embeddings and vector similarity.

- **Retrieval-Augmented Generation (RAG)** — Ground generated responses in relevant project context.

- **Conversational memory** — Maintain context across multiple messages and conversations using checkpoints.

- **Display checklist** - Displays a checklist with completed tasks.

- **Multi-agent orchestration** — Coordinate specialized AI agents to handle different developer tasks.

- **Supervisor agent** — Analyze user requests, delegate tasks, and coordinate agent execution.

- **AI-powered debugging** — Investigate errors and receive explanations based on available project context.

- **Code explanations** — Understand unfamiliar functions, concepts, and implementation details.

- **Specialized tools** — Search documentation, explain code, analyze errors, and retrieve related concepts.

- **Iterative agent workflows** — Allow agents to refine their results through controlled execution loops.

- **Evaluation system** — Assess retrieval quality, response relevance, agent performance, and task completion.

- **Source references** — Trace generated answers back to relevant documents.

- **Execution monitoring** — Track agent activity, tool calls, execution time, iterations, and token usage.

---

## 🧠 How it works

The agents are nodes in a [LangGraph](https://langchain-ai.github.io/langgraph/) `StateGraph`. They share one typed state:

```python
class State(TypedDict):
    task: str    # what the user asked for
    code: str    # generated code
    docs: str    # documentation and tests
```

The CLI picks which graph to build:

| Choice | Agent(s) | Graph |
|---|---|---|
| `1` | Code Generator | `generate_code` |
| `2` | Documentation Writer | `write_documentation` |
| `3` | Test Writer | `write_tests` |
| `4` | Full pipeline | `generate_code → write_documentation → write_tests` |

### Tool calling
DevBuddy combines a RAG pipeline with a multi-agent architecture orchestrated through LangGraph.

### Document Processing & Ingestion

1. Documents and source files are loaded using LangChain document loaders.
2. Extracted text is divided into smaller chunks using text splitters.
3. Embeddings are generated for each chunk.
4. Vectors, document content, and metadata are stored in ChromaDB.
5. The indexed content becomes available for semantic retrieval.

### Retrieval-Augmented Generation

1. A user submits a question.
2. The question is converted into an embedding using the same embedding model used during ingestion.
3. A retriever searches ChromaDB for semantically relevant chunks.
4. Retrieved context is passed into an LCEL pipeline.
5. A prompt template combines the retrieved context, user question, and relevant conversation history.
6. The language model generates a grounded response.
7. Source references are included to help trace the generated answer.

### Multi-Agent Orchestration

1. A user submits a developer-related task.
2. A Supervisor Agent analyzes the request and determines the appropriate workflow.
3. Specialized agents are selected according to the task.
4. Agents use tools such as RAG search, code analysis, and error investigation.
5. Agent results are passed back to the orchestration layer.
6. The Supervisor evaluates whether the task has been completed sufficiently.
7. If necessary, the workflow continues through a controlled iteration loop.
8. A final response is generated and returned to the user.

### Evaluation & Monitoring

DevBuddy includes an evaluation layer designed to measure the quality and reliability of its AI workflows.

Evaluation focuses on:

- **Retrieval relevance** — Whether retrieved chunks contain useful information.
- **Faithfulness** — Whether generated answers are supported by retrieved context.
- **Answer relevance** — Whether responses address the original question.
- **Tool selection** — Whether agents select appropriate tools.
- **Task completion** — Whether the multi-agent workflow achieves its objective.
- **Execution efficiency** — Number of iterations, tool calls, latency, and token usage.

The Code Generator binds the `create_code_file(filename, code)` tool to the model. A run looks like this:

1. The system prompt asks the model to reason first (**Thought**), then call the tool, then check the result (**Observation**).
2. The model answers with a tool call: a JSON object holding the file name and the complete code.
3. DevBuddy runs the tool, which creates any missing folders and writes the file.
4. The code is stored in the shared state, so the next agent can use it.

The prompt also tells the model to write modular, documented code with error handling and validation, and not to run it.

| Component | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI |
| LLM Framework | LangChain |
| Agent Orchestration | LangGraph |
| Language Models | OpenAI / Gemini |
| Prompt Management | LangChain Prompt Templates |
| Output Processing | LangChain Output Parsers |
| Pipeline Composition | LCEL / Runnables |
| Document Processing | LangChain Loaders & Splitters |
| Embeddings | OpenAI Embeddings |
| Vector Database | ChromaDB |
| Retrieval | LangChain Retrievers |
| Agents & Tools | LangChain / LangGraph |
| Agent Coordination | Supervisor-based orchestration |
| Conversational Memory | LangChain Chat History |
| RAG Evaluation | Ragas / Custom Evaluation |
| Agent Evaluation | Custom Evaluation Metrics |
| Monitoring | LangChain Callbacks |
| Frontend | React + Tailwind CSS |
| Database | SQLite |

### Error handling

- `LLMClient` validates the model name, temperature and API key before any request is made.
- The Code Generator catches rate limits (`ResourceExhausted`), network or key errors and returns a readable message instead of crashing.
- `gemini_errors.py` maps Gemini API status codes (400, 401, 429, 503 and others) to their cause, whether they can be retried and what to do.

### Document ingestion and vector search (RAG layer)

This part loads project files and makes them searchable. It is tested, and it is the foundation for giving the agents knowledge of an existing codebase.

1. `Loaders` reads `.pdf`, `.docx`, `.txt` and `.md` files.
2. `TextSplitter` cuts the text into overlapping chunks (default 1000 characters, 200 overlap) with LangChain's `RecursiveCharacterTextSplitter`.
3. `Embeddings` turns the chunks into vectors with the Gemini embedding model, in batches.
4. `VectorStore` stores them in [ChromaDB](https://www.trychroma.com/) with deterministic SHA-256 chunk IDs, so storing the same file again updates it instead of duplicating it.
5. `retrieve_from_vector(query)` embeds a question and returns the closest chunks.

---

## 📁 Project structure

## 🔗 LangChain & LangGraph Components

DevBuddy explores the core building blocks of the LangChain ecosystem and agent orchestration:

- **Models:** LLM integration and generation.
- **Prompts:** Reusable, structured prompt templates.
- **Output Parsers:** Structured response extraction.
- **Runnables / LCEL:** Composable execution pipelines.
- **Document Loaders & Splitters:** Document ingestion and processing.
- **Embeddings & Vector Stores:** Semantic representation and storage.
- **Retrievers:** Contextual information retrieval.
- **Chains:** Multi-step LLM workflows.
- **Agents & Tools:** Tool selection and execution.
- **LangGraph:** Stateful agent workflows and orchestration.
- **Supervisor Patterns:** Delegation and coordination between specialized agents.
- **Conditional Routing:** Dynamic workflow execution.
- **Iterative Loops:** Controlled agent refinement and task completion.
- **Chat History:** Context management across conversations.
- **Callbacks:** Execution tracking, logging, and monitoring.

---

## 📊 Evaluation Strategy

Evaluation is an important part of DevBuddy, focusing on both retrieval quality and multi-agent execution.

### RAG Evaluation

- Context precision
- Context recall
- Faithfulness
- Answer relevancy

### Multi-Agent Evaluation

- Agent selection accuracy
- Tool selection accuracy
- Task completion rate
- Final response quality
- Iteration efficiency
- Unnecessary tool invocation

### Execution Metrics

- Total execution time
- Number of agent iterations
- Tool invocation count
- Token consumption
- Workflow success and failure rates

---

## 📁 Project Structure

```text
devbuddy/
├── inference/
│   └── entry_point.py        # interactive CLI
├── workflow/
│   └── workflow.py           # builds the LangGraph graphs
├── backend/
│   ├── agents/
│   │   ├── coding_agent.py          # code generation with tool calling
│   │   ├── documentation_write.py   # documentation agent
│   │   └── test_writer.py           # unit test agent
│   ├── tools/create_code_file.py    # tool that writes files
│   ├── prompts/code_prompt/         # system prompt of the coding agent
│   ├── llm/llm_client.py            # Gemini client with input validation
│   ├── state/state.py               # shared graph state
│   ├── api_errors/gemini_errors.py  # Gemini error map
│   ├── ingestion/                   # loaders, text splitter, embeddings
│   ├── retrieval/vector_store.py    # ChromaDB storage and search
│   └── tests/                       # pytest tests (31)
├── pacman.py                 # example of code generated by DevBuddy
└── .github/workflows/ci.yml  # runs pytest on every push and pull request
=======
│   ├── ingestion/
│   │   ├── loaders.py
│   │   ├── splitter.py
│   │   └── embeddings.py
│   │
│   ├── retrieval/
│   │   ├── vectorstore.py
│   │   └── retriever.py
│   │
│   ├── chains/
│   ├── agents/
│   │   ├── supervisor.py
│   │   ├── research_agent.py
│   │   ├── code_analysis_agent.py
│   │   ├── debugging_agent.py
│   │   └── testing_agent.py
│   │
│   ├── tools/
│   ├── prompts/
│   ├── memory/
│   ├── parsers/
│   ├── evaluation/
│   ├── callbacks/
│   │
│   ├── config.py
│   └── main.py
│
├── frontend/
│
├── data/
│   └── chroma_db/
│
├── tests/
│   ├── test_loaders.py
│   ├── test_splitter.py
│   ├── test_embeddings.py
│   ├── test_retrieval.py
│   └── test_agents.py
│
├── requirements.txt
└── README.md
```

---

## 🛠️ Tech stack

| Area | Technology |
|---|---|
| Language | Python 3.13 |
| Agent orchestration | LangGraph |
| LLM framework | LangChain (`langchain-core`, tool calling) |
| Model | Google Gemini (`langchain-google-genai`, `google-genai`) |
| Embeddings | Gemini embeddings |
| Vector database | ChromaDB |
| Document parsing | `pypdf`, `docx2txt` |
| Testing | pytest, pytest-cov |
| CI | GitHub Actions, uv |

---

## 🚀 Getting started

### Requirements

- Python 3.13
- A [Gemini API key](https://aistudio.google.com/apikey)

### Install

```bash
git clone https://github.com/GeorgiosMavropoulos/DevBuddy
cd DevBuddy
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt langgraph langchain langchain-google-genai
```

### Configure

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key
MODEL=your_gemini_model_name
```

`MODEL` is the Gemini model ID that the agents use, for example one of the models listed in Google AI Studio.

### Run

```bash
python -m inference.entry_point
```

```text
 Enter software task or press /bye to exit: write a Pacman game trained with Q-learning

Choose an agent:
1. Code Generator - writes Python code for your task
2. Documentation Writer -explains the code
3. Test Writer - creates tests for the code
4. Full Pipeline - does all of the above

Select option (1-4): 4
```

Generated files are written relative to the folder you run the command from. `pacman.py` in this repository was produced this way.

---
DevBuddy aims to bring together document intelligence, semantic retrieval, multi-agent collaboration, and evaluation in one developer-focused application.

The project explores how LLMs, RAG pipelines, specialized agents, and evaluation techniques can work together to create a more reliable and useful AI-powered development assistant.

## ✅ Tests and CI

```bash
pytest -v
```

The 31 tests cover the ingestion and storage layer, with Gemini and ChromaDB mocked:

| File | Covers |
|---|---|
| `test_loaders.py` | file validation, PDF / DOCX / text loading, unsupported formats |
| `test_splitter.py` | input validation and error handling of the text splitter |
| `test_embeddings.py` | client setup, successful embedding and API errors |
| `test_vector.py` | argument validation, chunk IDs, storing, retrieval and ChromaDB init errors |

GitHub Actions installs the dependencies and runs `pytest` on every push and pull request.

---

## 🗺️ Roadmap

- [ ] Connect retrieval to the agents so they can use the project's own files as context
- [ ] A supervisor agent that picks and chains the other agents from the task itself
- [ ] Tests for the agents, the workflow and the file-writing tool
- [ ] Let the agent read the files it creates, check them, and fix errors on its own
- [ ] Evaluation of generated code and retrieval quality
- [  ] Create a user interface and ship it to the real world

---

## 📄 License

MIT

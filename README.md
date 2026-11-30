# DevBuddy 🧑‍💻

### Your AI-powered multi-agent companion for understanding codebases.

DevBuddy is an AI-powered developer assistant designed to make exploring, understanding, and debugging codebases easier.

It combines **Retrieval-Augmented Generation (RAG)**, multi-agent orchestration, conversational memory, and evaluation workflows to provide context-aware assistance based on project documentation and source files.

Instead of relying entirely on an LLM's general knowledge, DevBuddy retrieves relevant information from uploaded project files and coordinates specialized AI agents to analyze code, investigate errors, and generate grounded responses.

The goal is simple: make working with unfamiliar codebases less overwhelming through intelligent retrieval, collaborative AI agents, and measurable response quality.

---

## ✨ Features

- **Context-aware conversations** — Ask questions about your project and receive answers grounded in its documentation.
- **Document ingestion** — Upload and process files such as PDF, Markdown, TXT, DOCX, and source code files.
- **Semantic search** — Find relevant information using embeddings and vector similarity.
- **Retrieval-Augmented Generation (RAG)** — Ground generated responses in relevant project context.
- **Conversational memory** — Maintain context across multiple messages and conversations.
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

## 🧠 How It Works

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

---

## 🏗️ Architecture & Technologies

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

---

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
│
├── backend/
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

## 🎯 Project Goals

- Explore the practical implementation of LLM-powered applications.
- Understand and implement RAG systems beyond basic chatbot implementations.
- Build modular and reusable LangChain pipelines.
- Develop stateful multi-agent workflows using LangGraph.
- Experiment with Supervisor-based orchestration and specialized agents.
- Implement controlled agent loops and conditional workflow execution.
- Evaluate retrieval quality and generated response reliability.
- Measure and improve multi-agent performance and execution efficiency.
- Combine semantic retrieval with conversational context.
- Develop an application with a clean and intuitive user interface.

---

## 🚀 Vision

DevBuddy aims to bring together document intelligence, semantic retrieval, multi-agent collaboration, and evaluation in one developer-focused application.

The project explores how LLMs, RAG pipelines, specialized agents, and evaluation techniques can work together to create a more reliable and useful AI-powered development assistant.


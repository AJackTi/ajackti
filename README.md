<img src="./assets/banner.svg" alt="AJackTi: backend and AI engineering in Go, Rust and Python" width="100%">

I build backend services in **Go** and **Rust**, and retrieval and agent tooling in **Python**. Most of what I publish is meant to be cloned and run: service templates with tests and CI, and labs that work offline without an API key.

### Start here

**[RAG Mastery Roadmap](https://github.com/AJackTi/rag-mastery-roadmap)** is a guided path through nine retrieval-augmented generation projects, from a small LangChain pipeline to reranking, evaluation and guardrails. It includes a [decision matrix](https://github.com/AJackTi/rag-mastery-roadmap/blob/main/docs/DECISION_MATRIX.md) for choosing a stack, and is available in English and [Vietnamese](https://github.com/AJackTi/rag-mastery-roadmap/blob/main/README.vi.md).

### Service templates

| Project | What you get |
| --- | --- |
| [rust-clean-api-template](https://github.com/AJackTi/rust-clean-api-template) | CRUD API with Axum, SQLx and OpenAPI. Five crates enforce the architecture at compile time, and it runs with no external services. |
| [rust-proto-template](https://github.com/AJackTi/rust-proto-template) | Protobuf and gRPC starter with prost and tonic, Buf lint and breaking-change checks, and no `protoc` install. |
| [go-clean-architecture](https://github.com/AJackTi/go-clean-architecture) | HTTP service with PostgreSQL, idempotent creates, explicit migrations, graceful shutdown and a distroless image. |

### AI engineering

| Project | What it covers |
| --- | --- |
| [production-rag-example](https://github.com/AJackTi/production-rag-example) | Two-stage reranking, RAG evaluation, latency tracing, and prompt-injection and PII guardrails. |
| [langgraph-rag-example](https://github.com/AJackTi/langgraph-rag-example) | Agentic RAG with adaptive routing, corrective retrieval and self-reflection. |
| [agent-harness](https://github.com/AJackTi/agent-harness) | The policy, domain profiles and verification CLI I use to run coding agents across projects. |

<details>
<summary><b>More RAG labs</b>: one framework per repository</summary>
<br>

- [langchain-rag-example](https://github.com/AJackTi/langchain-rag-example): chunking, hybrid search, citations and evaluation
- [flowise-rag-example](https://github.com/AJackTi/flowise-rag-example): visual RAG workflows with REST and SSE APIs
- [anythingllm-rag-example](https://github.com/AJackTi/anythingllm-rag-example): private workspace RAG with embedded LanceDB
- [pathway-rag-example](https://github.com/AJackTi/pathway-rag-example): live indexing as documents change
- [privategpt-rag-example](https://github.com/AJackTi/privategpt-rag-example): local, air-gapped RAG
- [dify-rag-example](https://github.com/AJackTi/dify-rag-example): knowledge pipelines, hit testing and chatflow APIs

</details>

### Tools I reach for

**Services:** Go, Rust, Gin, Axum, gRPC, PostgreSQL, SQLite, Docker, GitHub Actions<br>
**AI:** Python, LangChain, LangGraph, Chroma, Ollama<br>
**Also explored:** [Solana](https://github.com/AJackTi/60-days-of-solana), [Starknet](https://github.com/AJackTi/starknet-first-smart-contract) and [Solidity](https://github.com/AJackTi/uniswap-v3-clone)

---

Tried one of these and something broke or was unclear? Open an issue on that repository. If it saved you time, a star helps other people find it.

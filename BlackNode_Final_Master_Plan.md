# BlackNode — Final Master Plan (Updated November 2025)

## API Testing & Developer Workflow (Postman & VS Code Extension)

**API Testing Approach:**

- BlackNode backend exposes HTTP endpoints (e.g., `/`, `/intent`, `/execute`) for agent orchestration and task execution.
- API endpoints are tested and documented using Postman collections. The provided collection (`postman/BlackNode.postman_collection.json`) includes sample requests for health checks, intent analysis, and task execution.
- No FastAPI-specific features are required; the backend is framework-agnostic at the HTTP level. You can use any HTTP server implementation.

**How to Use Postman for BlackNode:**

1. Import the Postman collection from `postman/BlackNode.postman_collection.json` into your Postman app.
2. Start the backend server (see backend README for instructions).
3. Run the sample requests (GET `/`, POST `/intent`, POST `/execute`) to verify backend functionality.
4. Use Postman to develop, debug, and document new endpoints as the system evolves.

**VS Code Extension Integration:**

- The `blacknode-helper` VS Code extension is the main user interface for developers.
- The extension can be enhanced to trigger API calls or run Postman collections directly from VS Code, streamlining the developer workflow.
- This approach ensures that API testing and agent orchestration are decoupled from any specific backend framework (such as FastAPI), supporting flexibility and extensibility.

**Summary:**

- BlackNode’s API layer is designed for maximum compatibility and ease of testing.
- Postman is the recommended tool for API testing and documentation.
- The VS Code extension provides a seamless developer experience, integrating with the backend via HTTP endpoints and supporting Postman-based workflows.

مُلخّص تنفيذي (Arabic summary)

- BlackNode هو AI Development Companion يقدّم خصوصية، تحكّم، ونظام متعدد الوكلاء (Multi-Agent). يركّز على قابلية التخصيص، قابلية التحجيم للمشاريع الضخمة، وExplainability عالية.
- هذه الوثيقة هي النسخة المجمّعة من الخطة، التحسينات الجديدة، ومعالجات نقاط الضعف.

**1) Core Vision**

- Purpose: Build an AI development companion alternative to Copilot/Gemini that prioritizes privacy, deep customization, multi-agent orchestration, and the ability to understand and operate on full codebases via a Project Graph.
- Key principles: Privacy-first, modular agents, explainability, progressive agent strength levels (device-aware), scale for large repos (10k–100k files).

**2) System Architecture**

- High level: Modular microservices where each Agent is a service. Communication via message queue (RabbitMQ or Kafka). API Gateway for VS Code extension and external integrations.

**2.1 Agents Architecture — Full 14 + 2 Extended List**

**Core Agents (Implemented / In-Progress):**

1. **BlackNode Core (Orchestrator)**: Central brain. Receives user intent, routes to agents, maintains context, orchestrates workflows, monitors health, recovers from failures.
2. **Intent Agent** ⭐ (NEW): Deep intent analysis. Understands user intent vs. surface-level request. Detects missing info, contradictions, and context-aware suggestions. Feeds structured intent to Planner.
3. **Spec/Logic Agent** ⭐ (NEW): Transforms intent into formal specifications, acceptance criteria, use-cases, and requirement documents. Ensures deterministic planning.
4. **Planner Agent** ⭐ (NEW): Builds User To-Do Tree and Internal To-Do Tree. Breaks tasks into steps, assigns priorities, routes to appropriate agents.
5. **Analyzer Agent**: Full project understanding. Scans all files/folders. Builds Project Graph (Neo4j): nodes (files, functions, classes), edges (imports, dependencies). Extracts AST, metadata.
6. **Code Executor / Rewriter Agent**: Applies code changes. Supports dry-run, diffs, patches, incremental updates. Runs in sandbox. Levels 1–3 for scope.
7. **Error Detector Agent**: Finds bugs. Static analysis, linting, runtime sandbox tests. Reports errors and fix suggestions.
8. **Git Agent**: Source control manager. Commits, branching, merges, conflict resolution, GitHub/GitLab API integration. Traceability snapshots.
9. **Extensions Agent**: Integrates VS Code extensions: ESLint, Prettier, Linters, Jest, Docker, SQL tools. Runs formatters, linters, debuggers.
10. **Optimizer Agent** ⭐ (NEW): Performance & code quality optimization. Detects bottlenecks, memory leaks, bad patterns. Writes profiling suggestions. Refactoring advice.
11. **Security Agent** ⭐ (NEW): Security scanner. Checks for vulnerabilities, secrets, SQL injection, auth logic issues. CVE scanning (future).
12. **Documentation Agent** ⭐ (NEW): Tech writer. Generates markdown docs, API specs, release notes from code.
13. **Capacitor Agent (Training Data Collector)**: Self-training collector. Gathers anonymized data from all agents. Builds training datasets for fine-tuning. Quality checks, labeling.
14. **Vision Agent** (Future): Image → code conversion. UI reverse-engineering, OCR, diagram analysis.

**Highly Recommended Extensions (Under Discussion):**

- **Testing Agent** ⭐ (Recommended): Writes unit, integration, API tests. Detects weak test coverage. Critical for enterprises.
- **DevOps Agent** ⭐ (Recommended): Generates Dockerfiles, CI/CD YAML, build pipelines, deployment helpers. Makes BlackNode a full dev lifecycle tool.

Agent Contracts / API

- Each agent should implement a stable control API (HTTP/gRPC): `POST /execute`, `GET /status`, `GET /tasks`, `POST /rollback`.
- Messages on the queue are typed (envelope with metadata): {id, type, origin, priority, payload, ttl, trace_id}.

**2.2 Infrastructure & Backend**

- Communication: RabbitMQ (prototype) → Kafka (scale) option.
- Storage:
  - Neo4j: Project Graph nodes/edges.
  - PostgreSQL: user accounts, preferences, User Tree snapshots, audit logs.
  - Redis: caching (graph chunks, analysis results), queue rate-limits.
  - Object Storage (S3-compatible): training artifacts, datasets, snapshots.
- Services: Each agent as containerized microservice with its own logs, metrics, and health checks.
- Observability: Centralized logging (ELK / Loki), tracing (OpenTelemetry), metrics (Prometheus+Grafana).
- Hosting: Start on free hosts for prototype; plan for migration to GPU-enabled providers (RunPod, LambdaLabs) for model inference/training.

**3) Data Pipeline & Automated Training**

- Flow:
  1. Capacitor Agent collects anonymized events and candidate training examples.
  2. Quality checks (auto + optional human review).
  3. DVC or MLflow to version data and models.
  4. Trigger training (LoRA/fine-tune) when thresholds met.
  5. Validate on test-suite and canary users.
  6. Deploy models per-agent and monitor.
- Tools: DVC/MLflow, Hugging Face model storage (or private registry), model registry for rollbacks.
- Safety: Remove private secrets and sensitive code unless user-authorized.

### Model Training Pipeline (DVC/MLflow)

- تم تنفيذ pipeline فعلي لجمع البيانات وتدريب النماذج باستخدام DVC وMLflow.
- جميع بيانات التدريب تُجمع تلقائيًا من CapacitorAgent وتُخزن في data/capacitor_events.json.
- يتم تنظيف البيانات، تدريب نموذج (تجريبي)، والتحقق من صحة النموذج تلقائيًا عبر pipeline.
- يمكن جدولة التدريب أو تشغيله يدويًا عبر `dvc repro`.
- جميع الخطوات والنتائج موثقة في dvc.yaml وscripts/.
- يمكن توسيع السكريبتات لدعم تدريب فعلي وتكامل مع MLflow.

**4) VS Code Extension (blacknode-helper)**

- UI features:
  - Task Panel with To-Do/User Tree and Internal Tree toggles.
  - Live agent logs and step-by-step tracing.
  - Inline explainability bubbles and "Why this change" modal.
  - Graph Inspector to view relationships between files/symbols.
  - Commands: `BlackNode: Explain`, `BlackNode: Fix file`, `BlackNode: Refactor module`, `BlackNode: Generate migration`.
- Interaction model: Extension → API Gateway → BlackNode Core → Planner/Agents. Use WebSocket for live logs.

**5) Handling Large Projects (Scalability Patterns)**

- Chunking: Analyze and process repo in chunks (file groups), stream results to Graph.
- Partial Graph Loading: Load only relevant graph partitions on demand.
- Lazy Analysis & Background Indexer: Schedule deep analysis for low-priority branches.
- File Prioritization: Prioritize files changed recently, touched by user, or referenced in active tasks.
- Parallelization: Dispatch tasks to multiple agents concurrently, coordinate via queue and prefetch.
- Caching: Cache ASTs, analysis results, and graph queries in Redis.
- Sandbox Execution: All code execution occurs in isolated sandboxes (container or process-level sandboxing) to prevent host compromise.

**6) Security & Privacy**

- Modes:
  - Local-only mode: All processing stays on user machine (optional future feature).
  - Cloud mode: Data anonymized by default, user-controlled sharing.
- Policies:
  - No training on private code without explicit opt-in.
  - Data anonymization and PII scrubbing in the Capacitor pipeline.
  - Strong auth: OAuth + API keys for extension + rate-limiting at API Gateway.
- Compliance: Clear privacy/ToS, logging of consent, and admin controls for enterprise.

**7) Business Strategy & Roadmap**

- Phases:
  - Prototype (open-source core) — free hosting, small models.
  - Beta (early-access paid tiers) — add hosted agents, user trees, Project Graph.
  - Pro (subscription, GPU-backed models, fine-tuned models).
  - Enterprise (privacy mode, on-premise, SLAs, dashboard insights).
- Pricing ideas: Freemium → $5–$9/month for early subscribers; add GPU credits, enterprise pricing.

**8) Monetization**

- SaaS subscriptions with tiered features.
- Add-ons: GPU credits, premium models, enterprise privacy mode, team/collaboration features.
- Marketplace integrations: paid extension capabilities, support packages.

**9) Strengths**

- Multi-agent modularity enables independent scaling and improvement.
- Explainability & User Tree improves developer trust and transparency.
- Architected for very large codebases with chunking and caching.
- Training/data pipeline enables continuous improvement.
- Privacy-first defaults and enterprise-ready options.

**10) Weaknesses & Mitigations**

- Heavy training costs → LoRA, automatic triggers, initial use of free GPUs (Colab), scheduled batching.
- Graph & scale complexity → partial graph loading, caching, background indexing.
- Agent synchronization → message queue with DLQ, retry policies, distributed tracing.

**Progress Update — 2025-11-19**

**Completed (prototype):**

- Backend HTTP endpoints for health (`/`), intent analysis (`/intent`), task execution (`/execute`), planner (`/planner`), test-generation and devops endpoints. Unit tests added and passing for core agents and `/planner` endpoint.
- **Infrastructure:** Added `docker-compose.yml`, `backend/Dockerfile`, and `docker-compose.override.yml` for local development with a bind-mount and `uvicorn --reload`. RabbitMQ, Redis, Neo4j, and Postgres are included in compose for local integration testing.
- **AnalyzerAgent:** Expanded to support TypeScript analysis using `ts-morph`. Merges TypeScript and Python project graphs for full-stack understanding.
- **VS Code Extension:** Implemented Explainability bubbles and Graph Inspector features. These provide insights into agent reasoning and project relationships directly within the editor.
- **DevOpsAgent:** Core logic implemented for generating Dockerfiles based on project specifications. Includes support for Python and Node.js projects with validation for required fields.
- **Testing & QA:**
  - `pytest` suite (backend) runs successfully in the dev environment.
  - Postman collection `postman/BlackNode.postman_collection.json` updated with environment variables (`{{host}}`, `{{port}}`) and a sample `/planner` request.
  - **E2E marker registered in pytest.ini** to suppress warnings for e2e tests.
  - **E2E test extended to run the full docker-compose stack** (not just RabbitMQ) for production-like integration.
  - **GitHub Actions workflow added** to run the e2e test on runners with Docker support (see `.github/workflows/e2e.yml`).
  - **Full MQ integration:** The message queue consumer now dispatches to all agent types based on the `target` field and validates the envelope schema. All agents can be invoked via MQ, enabling robust multi-agent orchestration.
  - **CI/Postman automation:** The Postman collection is now run in CI using newman after the stack is up, ensuring API contract and integration are validated automatically.
  - **Dev DX improvements:** Added a Makefile and dev.sh script for common developer tasks (start dev, run tests, run consumer, run Postman collection, stop/clean stack).
  - **Agent extensions & sandbox:** CodeExecutorAgent now supports safe sandboxed code execution, rollback, and dry-run modes for secure patching and testing. Stubs for rollback and sandboxing are implemented.
  - **Security & Auth:** All API endpoints now require an API key (`X-API-Key` header, configurable via `BACKEND_API_KEY` env var). Privacy defaults and secret scanning are documented in the master plan and code comments.

# الحالة الحالية (نوفمبر 2025)

## ملخص التنفيذ والتحليل

- جميع الوكلاء الأساسية موجودة كملفات Python، مع منطق فعلي أو stubs.
- AnalyzerAgent يدعم Python وTypeScript بالكامل، ويقوم بدمج الرسوم البيانية للمشروع.
- TestingAgent يولد اختبارات ويحلل التغطية.
- SecurityAgent وPerformanceAgent وDevOpsAgent وDocumentationAgent وVisionAgent موجودون كـ stubs أو منطق أولي.
- DevOpsAgent يدعم توليد Dockerfiles لمشاريع Python وNode.js.
- تكامل كامل مع RabbitMQ وNeo4j وPostgres وRedis وLoki وGrafana وOpenTelemetry.
- اختبارات وحدة وتكامل وE2E موجودة وتغطي معظم السيناريوهات.
- VS Code Extension MVP يعمل ويشمل ميزات explainability وGraph Inspector.
- جميع الـ API محمية بـ X-API-Key.
- التوثيق محدث، مع README لكل جزء.

## نقاط القوة

- بنية Modular قابلة للتوسع.
- دعم مشاريع ضخمة (Project Graph، chunking، caching).
- تكامل قوي مع أدوات المطورين (VS Code، Postman، CI).
- اختبارات شاملة وتكاملية.
- مراقبة وأمان مدمجين من البداية.
- سهولة إضافة وكلاء أو خدمات جديدة.

## نقاط الضعف

- بعض الوكلاء (DevOps, Vision, Documentation) ما زالوا stubs أو في مراحل أولية.
- دعم TypeScript/Frontend في AnalyzerAgent غير مكتمل (يركز على Python).
- اختبارات VS Code Extension محدودة جدًا.
- بعض ميزات explainability وGraph Inspector في الـ Extension غير منفذة بعد.
- لا يوجد حتى الآن دعم فعلي لتدريب النماذج (فقط pipeline وخطة).
- بعض ملفات التوثيق تحتاج تحديثات لتعكس آخر التغييرات البرمجية.

## قائمة التحسينات المقترحة (Q4-Q1 2026)

1. **استكمال منطق DevOpsAgent وVisionAgent وDocumentationAgent**
   - تنفيذ منطق DevOpsAgent لتوليد Dockerfiles وCI/CD YAML وbuild pipelines.
   - تطوير VisionAgent لدعم تحليل الصور وUI (OCR, UI reverse-engineering).
   - تطوير DocumentationAgent لتوليد توثيق تلقائي من الكود (docstrings, API specs, release notes).

2. **توسيع AnalyzerAgent ليشمل TypeScript**
   - دمج مكتبة ts-morph وتحليل ملفات TypeScript بالكامل.
   - دعم استخراج AST وGraph للعناصر البرمجية في الـ frontend.

3. **تغطية اختبارات VS Code Extension بشكل أوسع**
   - إضافة اختبارات فعلية لكل ميزة في الـ Extension.
   - اختبار التكامل مع الـ backend وواجهة المستخدم.

4. **تنفيذ ميزات explainability وGraph Inspector في الـ Extension**
   - إضافة explainability bubbles و"Why this change" modal.
   - تطوير Graph Inspector لعرض العلاقات بين الملفات والدوال.

5. **أتمتة نشر اللوجات والتتبع وربطها بجميع الوكلاء**
   - ربط جميع الوكلاء بـ OpenTelemetry وLoki.
   - إعداد لوحات Grafana لمراقبة الأداء والأخطاء.

6. **تحديث التوثيق باستمرار مع كل تطوير جديد**
   - تحديث README وملفات الخطة مع كل ميزة جديدة أو تغيير جوهري.

7. **تخطيط تدريجي لتدريب النماذج**
   - تنفيذ pipeline فعلي لجمع البيانات وتدريب النماذج (DVC/MLflow).
   - مراقبة التكلفة واستخدام LoRA وجدولة التدريب.

---

## خطة التنفيذ (Action Plan)

1. [ ] تنفيذ DevOpsAgent وVisionAgent وDocumentationAgent بمنطق فعلي.
2. [ ] توسعة AnalyzerAgent ليشمل TypeScript (ts-morph).
3. [ ] إضافة اختبارات شاملة لـ VS Code Extension.
4. [ ] تطوير explainability وGraph Inspector في الـ Extension.
5. [ ] ربط جميع الوكلاء بـ OpenTelemetry وLoki وتفعيل لوحات Grafana.
6. [ ] تحديث التوثيق مع كل تطوير.
7. [ ] تنفيذ pipeline فعلي لتدريب النماذج.

كل بند أعلاه يجب أن يتضمن اختبارات وتوثيق واضح.


# BlackNode Project Plan & Roadmap

## API Testing & Developer Workflow (Postman & VS Code Extension)

**API Testing Approach:**
- The BlackNode backend exposes HTTP endpoints (e.g., `/`, `/intent`, `/execute`) for agent orchestration and task execution.
- API endpoints are tested and documented using Postman collections. The provided collection (`postman/BlackNode.postman_collection.json`) includes sample requests for health checks, intent analysis, and task execution.
- No FastAPI-specific features are required; the backend is framework-agnostic at the HTTP level. Any HTTP server implementation is supported.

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
This document outlines the BlackNode project plan, including the overall structure, agent network, workflow, training pipeline, and key considerations for implementation and strategy.

## 1. Project Goal

An advanced SaaS tool, BlackNode, resembling GitHub Copilot but offering greater privacy and flexibility. It will operate as a network of specialized AI agents, working through a VS Code Extension and a dedicated Backend.

## 2. Development Phases

1.  **Prototype:** Initial development on free hosting with small, open-source AI models.
2.  **Automated Data Collection:** Implementation of the Capacitor Agent to automatically gather data.
3.  **Gradual Fine-tuning:** Iterative fine-tuning of custom AI models.
4.  **Scalability Transition:** Move to paid hosting and powerful GPU resources.
5.  **Advanced Features:** Integration of a Vision Agent for image/video analysis and efficient handling of large-scale projects.

## 3. Key Agents & Their Roles

*   **BlackNode Core:** Coordinator, manages user interactions, distributes tasks to other agents.
*   **Planner:** Constructs To-Do Trees (User & Internal), assigns tasks based on the Project Graph.
*   **Executor:** Executes code, applies modifications, resolves direct errors.
*   **Analyzer:** Reads all project files/folders (including `.git`, `.vscode`, `.env`) to build the Project Graph.
*   **Error Detector:** Identifies and suggests fixes for import, type, and runtime errors.
*   **Git Agent:** Manages Git operations: commits, branches, and history tracking.
*   **Extensions Agent:** Utilizes VS Code Extensions to enhance execution and analysis.
*   **Training / Capacitor Agent:** Gathers data from all agents to create datasets for future model training.
*   **Vision Agent (Future):** Analyzes images/videos, converts UI designs into code.

## 4. Project Graph Structure

*   **Tree Nodes:** Represents folders and files.
*   **Leaves:** Represents specific code entities like classes, functions, configuration files, and assets.
*   **Dependencies:** Defines relationships between code elements (imports, function calls, class inheritance).
*   **User Tree:** A simplified, interactive view for the user.
*   **Internal Tree:** Detailed, execution-specific view for agents.

## 5. BlackNode Agent Workflow

```
[User Intent]
     |
     v
[BlackNode Core] (Distributes tasks)
     |
     v
[Planner] (Builds To-Do Tree for agents)
     |
     v
[Analyzer] (Builds Project Graph from all files and folders)
     |
     v
[Executor] (Executes code changes and modifications)
     |
     v
[Error Detector] (Monitors for errors, suggests fixes)
     |
     v
[Git Agent] (Manages version control, commits, branches)
     |
     v
[Extensions Agent] (Integrates with VS Code Extensions for enhanced capabilities)
     |
     v
[Capacitor Agent] (Collects and prepares data for future model training)
     |
     v
(Optional) [Vision Agent] (Future: Analyzes UI, generates code)
```

## 6. Continuous Training Pipeline

```
[User Interaction]
       |
       v
[BlackNode Core & Agents]
       |
       v
[Capacitor Agent] (Data Collection)
       |
       v
[Data Pool] (Collected Raw Data)
       |
       v
[Quality Check] (Ensures data quality)
       |
       v
[Trigger Training] (Batch or Threshold-based training initiation)
       |
       v
[Fine-Tuning] (Models fine-tuned per Agent and for BlackNode Core)
       |
       v
[Validation] (Ensures model performance and stability)
       |
       v
[Deployment] (Updated Agents with new models)
       |
       v
[Feedback Loop] (Continuous learning from user interactions)
```

## 7. Supported Tools & Integrations

*   Auto String / JSON Tools
*   SQL Tools
*   Continuous Integration / Continuous Deployment (CI/CD) Tools
*   Lint Tools
*   Git / Repos Integration
*   VS Code Extensions Integration

## 8. Strengths of BlackNode

*   Integrated network of specialized agents.
*   Comprehensive and accurate Project Graph.
*   Adaptive AI through a continuous training pipeline.
*   Robust Git and VS Code Extensions support, with full project analysis capabilities.
*   Clear distinction between User Tree and Internal Tree for agents.
*   Future extensibility for advanced features (e.g., Vision Agent, large project handling).

## 9. Weaknesses & Proposed Solutions

| Weakness                      | Solution Proposed                                                                                                      |
| :---------------------------- | :--------------------------------------------------------------------------------------------------------------------- |
| Free Hosting Limitations      | Start with Prototype, transition to Paid Hosting + interactive Landing Page upon early revenue.                        |
| Training Large Models         | Utilize Colab / Free GPU initially, then transition to internal GPU infrastructure + gradual fine-tuning.                |
| High Complexity               | Define precise tasks and capability levels (Levels) for each agent.                                                    |
| Large Project Handling        | Implement Chunking + Incremental Project Graph updates + leverage Paid Hosting later.                                  |
| Vision Agent (Images/Videos)  | Postpone implementation until after a Paid Plan is established.                                                        |
| Training Resource Heavy       | Implement Batch training / Scheduled training; utilize Cloud GPU only when necessary.                                  |
| Large Projects Graph Performance | Implement Chunking + Redis as a cache + incremental graph updates to alleviate Neo4j load.                           |
| User Confusion with Many Agents | Provide a clear, interactive UI + detailed audit trail / hover-over explanations for agent actions.                    |
| Multi-Agent Coordination Issues | Implement a Message Queue (RabbitMQ/Kafka) with Retry logic + Dead Letter Queues (DLQ) + asynchronous handling + centralized logging. |
| User Confusion with Many Agents | Provide a clear, interactive UI + detailed audit trail / hover-over explanations for agent actions.                    |

---

## 🔟 BlackNode To-Do List & Roadmap

### Phase 1: Prototype & Core Setup (Focus: Functionality & Early Feedback)

*   **Core Architecture & Infrastructure:**
    *   [ ] Set up basic Backend structure for agent management.
    *   [ ] Develop initial VS Code Extension for user interaction.
    *   [ ] **Message Queue Implementation:** Integrate RabbitMQ as the message queue system for inter-agent communication.
    *   [ ] **Message Queue Resilience:** Implement Retry logic and Dead Letter Queues (DLQ) for critical agent tasks.
    *   [ ] **Project Graph Persistence:** Set up Neo4j for persistent Project Graph storage.
    *   [ ] **Centralized Error Logging:** Implement a robust, centralized error logging system across all agents.
    *   [ ] Plan basic containerization strategy (Docker) for core services.
*   **Agent Development (Level 1 Focus):**
    *   [ ] **BlackNode Core:** Implement basic task distribution.
    *   [ ] **Planner Agent:** Implement Level 1: Small projects To-Do Tree building.
    *   [ ] **Analyzer Agent:** Implement Level 1: Basic parsing for Project Graph.
    *   [ ] **Executor Agent:** Implement Level 1: Single file code execution/modification.
    *   [ ] **Git Agent:** Implement Level 1: Basic Git commands (commits, branches).
    *   [ ] **Capacitor Agent:** Implement Level 1: Basic data collection.
*   **VS Code Extension & UX:**
    *   [ ] Design initial User Tree Visualization (read-only for prototype).
    *   [ ] Implement basic "Explainability" for agent actions (e.g., simple log messages).
*   **AI & Data Pipeline:**
    *   [ ] Integrate small, open-source AI models for initial auto-complete/code suggestion.
*   **Strategic & Business:**
    *   [ ] Define initial target niche (e.g., Python projects or JavaScript web apps) for early feedback.
    *   [ ] Draft preliminary Legal & Privacy Terms of Service, considering data anonymization for training.
    *   [ ] Prepare prototype for initial client demos.

### Phase 2: Scalability, Refinement & Early Monetization (Focus: Performance & User Engagement)

*   **Core Architecture & Infrastructure:**
    *   [ ] **Project Graph Caching:** Integrate Redis as a caching layer for Neo4j to reduce DB load and improve read/write performance.
    *   [ ] **Incremental Project Graph Updates:** Implement mechanisms for incremental graph updates to optimize performance on large projects.
    *   [ ] Implement API Gateway pattern for robust backend-extension communication.
    *   [ ] **Sandbox Execution:** Implement sandbox execution for each agent to ensure fault isolation.
    *   [ ] **Observability:** Implement comprehensive monitoring, centralized logging, distributed tracing, and performance metrics for all agents.
    *   [ ] Establish basic CI/CD pipelines for core services and extension.
    *   [ ] Begin planning and budgeting for Paid Hosting and GPU infrastructure transition.
*   **Agent Development (Level 2 Focus):**
    *   [ ] **Planner Agent:** Upgrade to Level 2: Medium projects.
    *   [ ] **Analyzer Agent:** Upgrade to Level 2: Nested folders.
    *   [ ] **Executor Agent:** Upgrade to Level 2: Multi-file changes.
    *   [ ] **Error Detector:** Implement Level 1: Simple error detection (Import, Type).
    *   [ ] **Extensions Agent:** Implement Level 1: Basic extension integration.
    *   [ ] **Capacitor Agent:** Upgrade to Level 2: Agent-specific datasets.
*   **VS Code Extension & UX:**
    *   [ ] **Interactive User Tree:** Enhance User Tree Visualization with expandable/collapsible nodes and color-coded status.
    *   [ ] **User Tree Interaction:** Enable users to modify or prioritize tasks directly on the User Tree.
    *   [ ] **Detailed Explainability:** Implement hover-over explanations/tooltips for agent actions.
    *   [ ] **Summary Reports:** Implement summary reports for the user after major agent tasks or changes.
*   **AI & Data Pipeline:**
    *   [ ] **Data Versioning:** Implement DVC/MLflow for dataset and model versioning.
    *   [ ] **Batch Training & Threshold Trigger:** Implement batch-based training for AI models (e.g., scheduled daily/weekly or triggered by a data volume threshold) to optimize resource usage.
    *   [ ] Implement initial Quality Check and Validation steps in the training pipeline.
*   **Strategic & Business:**
    *   [ ] Launch paid Beta Program with selected users.
    *   [ ] Refine Legal & Privacy Terms, focusing on data anonymization strategies and IP considerations.
    *   [ ] Develop initial Freemium and Paid Extensions strategy, highlighting advanced features (e.g., advanced auto-complete, multi-file execution, Vision Agent).

### Phase 3: Advanced Features & Full Scaling (Focus: Market Leadership & Ecosystem)

*   **Core Architecture & Infrastructure:**
    *   [ ] Fully implement container orchestration (Kubernetes) for scalable deployments.
    *   [ ] Transition to Paid Hosting + dedicated GPU resources.
    *   [ ] Implement advanced security measures across the platform.
*   **Agent Development (Level 3 Focus):**
    *   [ ] **Planner Agent:** Upgrade to Level 3: Large projects.
    *   [ ] **Analyzer Agent:** Upgrade to Level 3: Full dependency analysis.
    *   [ ] **Executor Agent:** Upgrade to Level 3: Complex refactoring.
    *   [ ] **Error Detector:** Upgrade to Level 2/3: Complex logic errors, full project diagnostics.
    *   [ ] **Git Agent:** Upgrade to Level 2/3: Merge conflict resolution, multi-branch projects.
    *   [ ] **Extensions Agent:** Upgrade to Level 2/3: Auto-complete, debugging, complex orchestration.
    *   [ ] **Capacitor Agent:** Upgrade to Level 3: Full system training dataset generation.
    *   [ ] **Vision Agent:** Begin Level 1: Placeholder/initial integration.
*   **VS Code Extension & UX:**
    *   [ ] Refine UI/UX based on extensive user feedback.
*   **AI & Data Pipeline:**
    *   [ ] Implement advanced Monitoring and Rollback mechanisms for agent updates.
    *   [ ] Continuously improve Fine-tuning processes for all agents and core.
*   **Strategic & Business:**
    *   [ ] Expand market reach and refine monetization strategies.
    *   [ ] Develop comprehensive user and developer documentation.
    *   [ ] Implement gradual feature rollout (canary deployments) for new models/features.

---
This plan serves as a living document and will be updated as the project progresses.

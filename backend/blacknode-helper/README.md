# blacknode-helper README

## API Testing & Developer Workflow (Postman & Backend Integration)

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

This is the README for your extension "blacknode-helper". After writing up a brief description, we recommend including the following sections.

## Features

Describe specific features of your extension including screenshots of your extension in action. Image paths are relative to this README file.

For example if there is an image subfolder under your extension project workspace:

\!\[feature X\]\(images/feature-x.png\)

> Tip: Many popular extensions utilize animations. This is an excellent way to show off your extension! We recommend short, focused animations that are easy to follow.

## Requirements

If you have any requirements or dependencies, add a section describing those and how to install and configure them.

## Extension Settings

Include if your extension adds any VS Code settings through the `contributes.configuration` extension point.

For example:

This extension contributes the following settings:

- `myExtension.enable`: Enable/disable this extension.
- `myExtension.thing`: Set to `blah` to do something.

## Known Issues

Calling out known issues can help limit users opening duplicate issues against your extension.

## Release Notes

Users appreciate release notes as you update your extension.

### 1.0.0

Initial release of ...

### 1.0.1

Fixed issue #.

### 1.1.0

Added features X, Y, and Z.

## Explainability & Graph Inspector

- **Explainability Bubble:**
  - Select code and run the `Show Explainability Bubble` command to get an explanation from the backend (requires backend running at <http://localhost:8000/explain>).
- **Graph Inspector:**
  - Run the `Open Graph Inspector` command to view the current Project Graph fetched from the backend (<http://localhost:8000/project-graph>). The graph is shown in a webview panel (JSON for now; can be extended to a visual graph).

> Ensure the backend is running and accessible for these features to work.

---

## Following extension guidelines

Ensure that you've read through the extensions guidelines and follow the best practices for creating your extension.

- [Extension Guidelines](https://code.visualstudio.com/api/references/extension-guidelines)

## Working with Markdown

You can author your README using Visual Studio Code. Here are some useful editor keyboard shortcuts:

- Split the editor (`Cmd+\` on macOS or `Ctrl+\` on Windows and Linux).
- Toggle preview (`Shift+Cmd+V` on macOS or `Shift+Ctrl+V` on Windows and Linux).
- Press `Ctrl+Space` (Windows, Linux, macOS) to see a list of Markdown snippets.

## For more information

- [Visual Studio Code's Markdown Support](http://code.visualstudio.com/docs/languages/markdown)
- [Markdown Syntax Reference](https://help.github.com/articles/markdown-basics/)

**Enjoy!**

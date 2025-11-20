import * as assert from 'assert';
import * as vscode from 'vscode';

describe('Analyzer & UI Integration Test', function () {
    this.timeout(20000);

    it('should analyze project and display graph nodes/edges', async () => {
        // Execute the BlackNode: Analyze Project command
        await vscode.commands.executeCommand('blacknode.analyzeProject');

        // Wait for the Graph Inspector panel to open
        const graphPanel = vscode.window.visibleTextEditors.find(
            editor => editor.document.fileName.includes('GraphInspector')
        );
        assert.ok(graphPanel, 'Graph Inspector panel did not open');

        // Simulate waiting for data to load (replace with event-based wait if available)
        await new Promise(resolve => setTimeout(resolve, 3000));

        // Check for nodes and edges in the panel (mocked selector, adjust as needed)
        // This part depends on your actual implementation
        // For example, you might expose a VS Code API or global state for test access
        const nodesCount = (global as any).blacknodeGraphNodesCount;
        const edgesCount = (global as any).blacknodeGraphEdgesCount;
        assert.ok(nodesCount >= 1, 'No nodes found in Graph Inspector');
        assert.ok(edgesCount >= 1, 'No edges found in Graph Inspector');
    });
});

import * as assert from 'assert';
import * as vscode from 'vscode';

describe('Executor & Explainability Integration Test', function () {
    this.timeout(20000);

    it('should fix file and show explainability bubble', async () => {
        // Open a file with a known error (replace with actual test file path)
        const testFileUri = vscode.Uri.file('/workspaces/BlackNode/backend/blacknode-helper/src/test/suite/e2e/testfile_with_error.py');
        const doc = await vscode.workspace.openTextDocument(testFileUri);
        await vscode.window.showTextDocument(doc);

        // Execute the BlackNode: Fix File command
        await vscode.commands.executeCommand('blacknode.fixFile');

        // Wait for the fix and explainability bubble (replace with event-based wait if available)
        await new Promise(resolve => setTimeout(resolve, 3000));

        // Check that the file was fixed (mocked selector, adjust as needed)
        const fileFixed = (global as any).blacknodeFileFixed;
        assert.ok(fileFixed, 'File was not fixed by Code Executor');

        // Check for explainability bubble (mocked selector, adjust as needed)
        const explainBubble = (global as any).blacknodeExplainabilityBubble;
        assert.ok(explainBubble, 'Explainability bubble did not appear');
    });
});

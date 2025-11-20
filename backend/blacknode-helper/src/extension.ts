// The module 'vscode' contains the VS Code extensibility API
// Import the module and reference it with the alias vscode in your code below
import * as vscode from 'vscode';

// This method is called when your extension is activated
// Your extension is activated the very first time the command is executed
export function activate(context: vscode.ExtensionContext) {

	console.log('Congratulations, your extension "blacknode-helper" is now active!');

	const helloDisposable = vscode.commands.registerCommand('blacknode-helper.helloWorld', () => {
		vscode.window.showInformationMessage('Hello World from blacknode-helper!');
	});

	const explainDisposable = vscode.commands.registerCommand('blacknode-helper.explainabilityBubble', () => {
		showExplainabilityBubble('This change improves code clarity and maintainability.');
	});

	const graphDisposable = vscode.commands.registerCommand('blacknode-helper.openGraphInspector', () => {
		openGraphInspector();
	});

	context.subscriptions.push(helloDisposable, explainDisposable, graphDisposable);
}



// Explainability Bubble: fetches explanation from backend and shows it
async function showExplainabilityBubble(defaultMessage: string) {
	let explanation = defaultMessage;
	try {
		// Example: get explanation for current file/selection
		const editor = vscode.window.activeTextEditor;
		let file = editor?.document.uri.fsPath;
		let selection = editor?.selection;
		let code = selection && editor ? editor.document.getText(selection) : '';
		// Call backend API for explanation
		const resp = await fetch('http://localhost:8000/explain', {
			method: 'POST',
			headers: { 'Content-Type': 'application/json', 'X-API-Key': 'dev' },
			body: JSON.stringify({ file, code })
		});
		if (resp.ok) {
			const data: any = await resp.json();
			if (data.explanation) explanation = data.explanation;
		}
	} catch (e) {
		// fallback to default
	}
	vscode.window.showInformationMessage(`🧠 Why this change?\n${explanation}`);
}

// Graph Inspector: fetches project graph from backend and visualizes it
async function openGraphInspector() {
	const panel = vscode.window.createWebviewPanel(
		'blacknodeGraphInspector',
		'BlackNode Graph Inspector',
		vscode.ViewColumn.Beside,
		{ enableScripts: true }
	);
	panel.webview.html = `<html><body><h2>Project Graph Inspector</h2><div id='graph'></div><script>
	async function fetchGraph() {
		try {
			const resp = await fetch('http://localhost:8000/project-graph', { headers: { 'X-API-Key': 'dev' } });
			if (!resp.ok) throw new Error('Failed to fetch graph');
			const graph = await resp.json();
			document.getElementById('graph').innerText = JSON.stringify(graph, null, 2);
			// TODO: Add real visualization (e.g., D3.js)
		} catch (e) {
			document.getElementById('graph').innerText = 'Error loading graph.';
		}
	}
	fetchGraph();
	</script></body></html>`;
}

export function deactivate() { }

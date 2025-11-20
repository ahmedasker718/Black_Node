// TypeScript AST/Graph extraction for BlackNode AnalyzerAgent
// This script uses ts-morph to parse TypeScript files and output a project graph (JSON)

const { Project } = require('ts-morph');
const fs = require('fs');
const path = require('path');

function analyzeTsProject(rootDir) {
    const project = new Project({
        tsConfigFilePath: path.join(rootDir, 'tsconfig.json'),
        skipAddingFilesFromTsConfig: false,
    });
    const files = project.getSourceFiles();
    const graph = { files: [], symbols: {}, imports: {}, edges: [] };

    files.forEach(file => {
        const filePath = file.getFilePath();
        graph.files.push(filePath);
        graph.symbols[filePath] = { functions: [], classes: [] };
        graph.imports[filePath] = [];

        file.getFunctions().forEach(fn => {
            graph.symbols[filePath].functions.push(fn.getName());
        });
        file.getClasses().forEach(cls => {
            graph.symbols[filePath].classes.push(cls.getName());
        });
        file.getImportDeclarations().forEach(imp => {
            graph.imports[filePath].push(imp.getModuleSpecifierValue());
            graph.edges.push({ from: filePath, to: imp.getModuleSpecifierValue() });
        });
    });
    return graph;
}

if (require.main === module) {
    const root = process.argv[2] || process.cwd();
    const graph = analyzeTsProject(root);
    fs.writeFileSync('ts_project_graph.json', JSON.stringify(graph, null, 2));
    console.log('TypeScript project graph written to ts_project_graph.json');
}

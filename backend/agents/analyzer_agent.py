import ast
import os
import fnmatch
import logging
import hashlib
import time
from typing import Dict, Any
from neo4j import GraphDatabase

from backend.agents.base_agent import BaseAgent
from backend.urp import URPMixin

logging.basicConfig(level=logging.INFO)


class AnalyzerAgent(BaseAgent, URPMixin):
    """AnalyzerAgent: builds a lightweight project graph by scanning files,
    extracting imports, classes and functions. Implements a simple cache
    to support fast repeated queries. Integrates a minimal URP pipeline for predictable reasoning.
    """

    def __init__(self, agent_id: str = "analyzer-agent", neo4j_uri=None, neo4j_user=None, neo4j_password=None):
        super().__init__(agent_id)
        # cache structure:
        # - snapshot: overall hash
        # - file_mtimes: {abs_path: mtime}
        # - file_analysis: {abs_path: {'imports':[], 'functions':[], 'classes':[]}}
        # - file_list: sorted list of all .py files
        # - module_index: {dotted_name: file_path}
        # - graph: last full graph
        # - known_files: set of files seen in last scan (for lightweight file-watcher)
        self.cache = {
            'snapshot': None,
            'file_mtimes': {},
            'file_analysis': {},
            'file_list': None,
            'module_index': None,
            'graph': None,
            'known_files': set(),
        }
        self._file_watcher = None

        if neo4j_uri and neo4j_user and neo4j_password:
            self.driver = GraphDatabase.driver(
                neo4j_uri, auth=(neo4j_user, neo4j_password))
        else:
            self.driver = None

    def close(self):
        if self.driver:
            self.driver.close()

    def _hash_path_snapshot(self, root: str) -> str:
        """Create a quick fingerprint of directory state (file mtimes)."""
        h = hashlib.sha1()
        for dirpath, _, filenames in os.walk(root):
            for fn in sorted(filenames):
                if not fn.endswith('.py'):
                    continue
                fp = os.path.join(dirpath, fn)
                try:
                    m = os.path.getmtime(fp)
                except OSError:
                    m = 0
                h.update(f"{fp}:{m}".encode())
        return h.hexdigest()

    def _scan_files_fast(self, root_path: str) -> set:
        """Quick scan for all .py files (no parsing, just path discovery).
        Returns a set of absolute paths. Used by file-watcher to detect new/deleted files.
        """
        files = set()
        for dirpath, _, filenames in os.walk(root_path):
            # skip hidden directories
            if '/.' in dirpath or '\\.' in dirpath:
                continue
            for fname in fnmatch.filter(filenames, '*.py'):
                files.add(os.path.abspath(os.path.join(dirpath, fname)))
        return files

    def _update_file_list_incrementally(self, root_path: str) -> list:
        """Lightweight file-watcher: detect new/deleted files since last scan.
        Updates file_list and known_files incrementally without full reparsing.
        Returns updated file_list (sorted).
        """
        # If a FileWatcher is active and has known_files, use it directly to avoid os.walk
        if getattr(self, '_file_watcher', None) and self.cache.get('known_files'):
            current_files = set(self.cache.get('known_files'))
        else:
            current_files = self._scan_files_fast(root_path)
        known = self.cache.get('known_files', set())

        # detect changes
        new_files = current_files - known
        deleted_files = known - current_files

        # update cache file_list and known_files
        if self.cache.get('file_list') is None:
            # first run: build file list from scratch
            file_list = sorted(list(current_files))
        else:
            # incremental update: remove deleted, add new
            file_list = self.cache['file_list']
            for f in deleted_files:
                if f in file_list:
                    file_list.remove(f)
                # also purge from analysis caches
                self.cache['file_mtimes'].pop(f, None)
                self.cache['file_analysis'].pop(f, None)
            for f in new_files:
                if f not in file_list:
                    file_list.append(f)
            file_list = sorted(file_list)

        self.cache['known_files'] = current_files.copy()
        self.cache['file_list'] = file_list
        return file_list

    def start_file_watcher(self, root_path: str):
        """Start a watchdog-based file watcher to keep `known_files` and `file_list` updated.

        Safe: if `watchdog` is not installed the watcher is a no-op and a warning is logged.
        """
        try:
            from backend.file_watcher import FileWatcher
        except Exception:
            logging.warning(
                "FileWatcher module unavailable; real-time watcher not started.")
            return

        # callback to apply filesystem events into analyzer cache
        def _on_fs_event(event_type, path):
            if not path.endswith('.py'):
                return
            abs_p = os.path.abspath(path)
            known = set(self.cache.get('known_files') or set())
            fl = list(self.cache.get('file_list') or [])

            if event_type in ('created', 'moved'):
                known.add(abs_p)
                if abs_p not in fl:
                    fl.append(abs_p)
            elif event_type == 'deleted':
                if abs_p in known:
                    known.remove(abs_p)
                if abs_p in fl:
                    fl.remove(abs_p)
                self.cache['file_mtimes'].pop(abs_p, None)
                self.cache['file_analysis'].pop(abs_p, None)

            self.cache['known_files'] = known
            self.cache['file_list'] = sorted(fl)
            # rebuild module index incrementally
            try:
                self.cache['module_index'] = self._rebuild_module_index(
                    root_path, self.cache['file_list'])
            except Exception:
                pass

        fw = FileWatcher(root_path, _on_fs_event)
        if fw.available:
            # initial populate using fast scan
            initial = self._scan_files_fast(root_path)
            self.cache['known_files'] = initial.copy()
            self.cache['file_list'] = sorted(list(initial))
            self.cache['module_index'] = self._rebuild_module_index(
                root_path, self.cache['file_list'])
            fw.start()
            self._file_watcher = fw
        else:
            logging.warning("watchdog not available; FileWatcher not started.")

    def stop_file_watcher(self):
        try:
            if self._file_watcher:
                self._file_watcher.stop()
                self._file_watcher = None
        except Exception:
            pass

    def _rebuild_module_index(self, root_path: str, file_list: list) -> dict:
        """Rebuild module index from file_list (quick mapping, no parsing).
        Maps dotted module names to file paths for import resolution.
        """
        module_index = {}
        for f in file_list:
            rel = os.path.relpath(f, root_path)
            parts = rel.split(os.sep)
            if parts[-1] == '__init__.py':
                mod = '.'.join(parts[:-1])
            else:
                # strip .py extension
                mod = '.'.join(parts)[
                    :-3] if rel.endswith('.py') else '.'.join(parts)
            module_index[mod] = f
        return module_index

    def build_project_graph(self, root_path: str, paths: list = None, full_parsing: bool = False, ts_root: str = None) -> Dict[str, Any]:
        """Scan `root_path` for Python files and (optionally) TypeScript project, returning a unified project graph."""
        import subprocess
        import json
        root_path = os.path.abspath(root_path)
        files = []
        imports = {}
        symbols = {}

        # --- Python analysis (existing logic) ---
        prev_file_list = list(self.cache.get('file_list') or [])
        file_list = self._update_file_list_incrementally(root_path)
        if paths is None and not full_parsing and prev_file_list and prev_file_list == file_list and self.cache.get('graph') is not None:
            py_graph = self.cache.get('graph')
        else:
            if paths is not None:
                norm_paths = [os.path.abspath(os.path.join(
                    root_path, p)) if not os.path.isabs(p) else p for p in paths]
                iterator_files = [f for f in file_list if f in norm_paths]
            else:
                iterator_files = list(file_list)
            files = list(file_list)
            if full_parsing:
                self._parse_files_eager(
                    root_path, iterator_files, imports, symbols)
            else:
                self._extract_imports_fast(iterator_files, imports)
            module_index = self._rebuild_module_index(root_path, files)
            self.cache['module_index'] = module_index
            edges = []
            dag = {f: set() for f in files}
            for src, imps in imports.items():
                for imp in imps:
                    parts = imp.split('.')
                    resolved = None
                    mi = self.cache.get('module_index') or module_index
                    for i in range(len(parts), 0, -1):
                        attempt = '.'.join(parts[:i])
                        if attempt in mi:
                            resolved = mi[attempt]
                            break
                    if resolved:
                        edges.append(
                            {'from': src, 'to': resolved, 'import': imp})
                        dag[src].add(resolved)
                    else:
                        edges.append({'from': src, 'to': None, 'import': imp})
            py_graph = {
                'files': files,
                'imports': imports,
                'symbols': symbols,
                'edges': edges,
                'dag': {k: list(v) for k, v in dag.items()},
                'generated_at': time.time(),
            }
            if paths is None and full_parsing:
                self.cache['graph'] = py_graph

        # --- TypeScript analysis (ts-morph integration) ---
        ts_graph = None
        if ts_root:
            ts_json = os.path.join(ts_root, 'ts_project_graph.json')
            try:
                # Run the ts-morph script to generate ts_project_graph.json
                subprocess.run([
                    'node',
                    os.path.join(os.path.dirname(__file__),
                                 'analyze_ts_project.js'),
                    ts_root
                ], check=True)
                # Read the output
                if os.path.exists(ts_json):
                    with open(ts_json, 'r', encoding='utf-8') as f:
                        ts_graph = json.load(f)
            except Exception as e:
                logging.warning(f"TypeScript analysis failed: {e}")

        # --- Merge Python and TypeScript graphs ---
        if ts_graph:
            # Merge files, imports, symbols, edges, dag
            merged = dict(py_graph)
            merged['files'] = list(set(merged['files'])
                                   | set(ts_graph.get('files', [])))
            # Merge dicts (Python and TS)
            for k in ['imports', 'symbols']:
                merged[k] = dict(merged[k])
                merged[k].update(ts_graph.get(k, {}))
            # Merge edges
            merged['edges'] = list(merged['edges']) + \
                list(ts_graph.get('edges', []))
            # Merge dag (simple union)
            dag = dict(merged.get('dag', {}))
            for k, v in ts_graph.get('dag', {}).items():
                dag[k] = list(set(dag.get(k, [])) | set(v))
            merged['dag'] = dag
            merged['generated_at'] = time.time()
            return merged
        else:
            return py_graph

    def _parse_files_eager(self, root_path: str, file_list: list, imports: dict, symbols: dict) -> None:
        """Eagerly parse all files (original behavior)."""
        for fp in file_list:
            try:
                with open(fp, 'r', encoding='utf-8') as f:
                    src = f.read()
            except Exception:
                src = ''

            # determine if we need to (re)parse this file
            try:
                m = os.path.getmtime(fp)
            except OSError:
                m = 0

            cached_m = self.cache['file_mtimes'].get(fp)
            need_parse = False
            if cached_m is None or cached_m != m:
                need_parse = True

            if not need_parse and fp in self.cache['file_analysis']:
                # reuse cached analysis
                analysis = self.cache['file_analysis'][fp]
                imports[fp] = list(analysis.get('imports', []))
                symbols[fp] = {"functions": list(analysis.get(
                    'functions', [])), "classes": list(analysis.get('classes', []))}
            else:
                imports[fp] = []
                symbols[fp] = {"functions": [], "classes": []}
                try:
                    tree = ast.parse(src)
                except Exception:
                    # store empty analysis to avoid reparse thrash
                    self.cache['file_mtimes'][fp] = m
                    self.cache['file_analysis'][fp] = {
                        'imports': [], 'functions': [], 'classes': []}
                    continue

                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for n in node.names:
                            imports[fp].append(n.name)
                    elif isinstance(node, ast.ImportFrom):
                        module = node.module or ''
                        for n in node.names:
                            imports[fp].append(
                                f"{module}.{n.name}" if module else n.name)
                    elif isinstance(node, ast.FunctionDef):
                        symbols[fp]["functions"].append(node.name)
                    elif isinstance(node, ast.ClassDef):
                        symbols[fp]["classes"].append(node.name)
                # cache results
                self.cache['file_mtimes'][fp] = m
                self.cache['file_analysis'][fp] = {'imports': list(imports[fp]), 'functions': list(
                    symbols[fp]['functions']), 'classes': list(symbols[fp]['classes'])}

    def _extract_imports_fast(self, file_list: list, imports: dict) -> None:
        """Extract imports via quick regex scan (no AST parsing) for lazy parsing mode."""
        import re

        # Regex patterns for common import statements (quick approximation)
        import_pattern = re.compile(
            r'^(?:from\s+[\w.]+\s+)?import\s+[\w\s,.*]', re.MULTILINE)

        for fp in file_list:
            imports[fp] = []
            try:
                with open(fp, 'r', encoding='utf-8') as f:
                    # Read only first 2000 chars (usually imports are at top of file)
                    src = f.read(2000)
            except Exception:
                src = ''

            # Find all import lines
            for match in import_pattern.finditer(src):
                line = match.group(0)
                # Extract module/function names (simple heuristic)
                tokens = line.split()
                for i, token in enumerate(tokens):
                    if token in ('import', 'from'):
                        continue
                    if token.startswith('#'):
                        break
                    if token not in ('as',):
                        imports[fp].append(token.rstrip(','))

    def execute_task(self, task_details: dict) -> dict:
        """Execute an analysis task with URP pipeline."""
        # run URP first and then produce graph data
        context = {'cwd': task_details.get('root', '.')}
        urp = self.run_urp(task_details, context)
        root = task_details.get('root', '.')
        # use lazy parsing by default for speed
        graph = self.build_project_graph(root, full_parsing=False)
        return {'urp': urp, 'graph': graph}

    def analyze_file(self, file_path):
        """Analyze a Python file and insert nodes/edges into Neo4j."""
        with open(file_path, 'r') as file:
            tree = ast.parse(file.read(), filename=file_path)

        nodes = []
        edges = []

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                nodes.append({
                    'type': 'Function',
                    'name': node.name,
                    'file': file_path
                })
            elif isinstance(node, ast.ClassDef):
                nodes.append({
                    'type': 'Class',
                    'name': node.name,
                    'file': file_path
                })

        self._insert_into_neo4j(nodes, edges)

    def _insert_into_neo4j(self, nodes, edges):
        """Insert nodes and edges into Neo4j."""
        with self.driver.session() as session:
            for node in nodes:
                session.run(
                    "MERGE (n:Node {type: $type, name: $name, file: $file})",
                    type=node['type'], name=node['name'], file=node['file']
                )

            for edge in edges:
                session.run(
                    "MERGE (a:Node {name: $start})\n"
                    "MERGE (b:Node {name: $end})\n"
                    "MERGE (a)-[:DEPENDS_ON]->(b)",
                    start=edge['start'], end=edge['end']
                )

    def get_dependents(self, symbol: str, file: str = None) -> list:
        """Query Neo4j for functions/classes that depend on a given symbol (by name, optionally file)."""
        if not self.driver:
            logging.warning(
                "No Neo4j driver configured; returning empty list.")
            return []
        query = (
            "MATCH (n:Node)-[:DEPENDS_ON]->(m:Node) "
            "WHERE m.name = $symbol "
        )
        params = {"symbol": symbol}
        if file:
            query += "AND m.file = $file "
            params["file"] = file
        query += "RETURN n.name as dependent"
        with self.driver.session() as session:
            result = session.run(query, **params)
            return [record["dependent"] for record in result]

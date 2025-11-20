import os
import shutil
import difflib
import logging
from typing import Dict, Any

from backend.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)


class CodeExecutorAgent(BaseAgent):
    """
    CodeExecutorAgent: Applies safe patches to files (with backups),
    provides dry-run syntax checks and returns unified diffs for review.
    """

    def __init__(self, agent_id: str = "code-executor-agent"):
        super().__init__(agent_id)

    def _backup(self, file_path: str) -> str:
        bak = f"{file_path}.bak"
        try:
            shutil.copyfile(file_path, bak)
        except Exception:
            # ignore if copy fails (file may not exist)
            pass
        return bak

    def dry_run(self, file_path: str, new_content: str) -> Dict[str, Any]:
        """Perform a dry-run syntax check for Python files.

        For other languages this is a noop and returns success:
        """
        if file_path.endswith('.py'):
            try:
                compile(new_content, file_path, 'exec')
                return {"ok": True, "error": None}
            except Exception as e:
                return {"ok": False, "error": str(e)}
        return {"ok": True, "error": None}

    def apply_patch(self, file_path: str, new_content: str, make_backup: bool = True) -> Dict[str, Any]:
        orig = ''
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    orig = f.read()
            except Exception:
                orig = ''

        if make_backup and orig:
            self._backup(file_path)

        # write new content
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)

        diff = ''.join(difflib.unified_diff(orig.splitlines(keepends=True), new_content.splitlines(keepends=True), fromfile=file_path + '.orig', tofile=file_path))

        return {"patched": True, "diff": diff}

    def rollback(self, file_path: str) -> Dict[str, Any]:
        bak = f"{file_path}.bak"
        if os.path.exists(bak):
            shutil.copyfile(bak, file_path)
            return {"rolled_back": True}
        return {"rolled_back": False, "error": "No backup found"}

    def sandboxed_exec(self, code: str, timeout: int = 2) -> Dict[str, Any]:
        import subprocess, tempfile
        with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False) as tf:
            tf.write(code)
            tf.flush()
            tf_name = tf.name
        try:
            result = subprocess.run(['python3', tf_name], capture_output=True, text=True, timeout=timeout)
            return {"exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
        except subprocess.TimeoutExpired:
            return {"exit_code": -1, "error": "timeout"}
        except Exception as e:
            return {"exit_code": -1, "error": str(e)}
        finally:
            os.unlink(tf_name)

    def execute_task(self, task_details: dict) -> dict:
        mode = task_details.get('mode', 'patch')
        path = task_details.get('file_path')
        content = task_details.get('content', '')
        if mode == 'dry_run':
            return self.dry_run(path, content)
        elif mode == 'patch':
            check = self.dry_run(path, content)
            if not check.get('ok'):
                return {"status": "failed_syntax", "error": check.get('error')}
            res = self.apply_patch(path, content, make_backup=True)
            return {"status": "patched", "diff": res.get('diff')}
        elif mode == 'rollback':
            return self.rollback(path)
        elif mode == 'sandbox':
            return self.sandboxed_exec(content, timeout=task_details.get('timeout', 2))
        else:
            return {"error": f"Unknown mode: {mode}"}

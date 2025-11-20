"""FileWatcher abstraction using watchdog when available.

Provides a simple API:
  fw = FileWatcher(root, callback)
  fw.start()
  fw.stop()

Callback signature: callback(event_type: str, path: str)
event_type in {'created', 'deleted', 'moved', 'modified'}

"""FileWatcher with watchdog if available, otherwise a polling fallback.

API:
  fw = FileWatcher(root, callback)
  fw.start()
  fw.stop()

Callback signature: callback(event_type: str, path: str)
event_type in {'created', 'deleted', 'moved', 'modified'}
"""
import logging
import threading
import time
import os

logger = logging.getLogger(__name__)

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    _WATCHDOG_AVAILABLE = True
except Exception:
    Observer = None
    FileSystemEventHandler = object
    _WATCHDOG_AVAILABLE = False


class _Handler(FileSystemEventHandler):
    def __init__(self, callback):
        super().__init__()
        self._cb = callback

    def on_created(self, event):
        if event.is_directory:
            return
        self._cb('created', event.src_path)

    def on_deleted(self, event):
        if event.is_directory:
            return
        self._cb('deleted', event.src_path)

    def on_moved(self, event):
        if event.is_directory:
            return
        # report dest path
        self._cb('moved', event.dest_path)

    def on_modified(self, event):
        if event.is_directory:
            return
        self._cb('modified', event.src_path)


class FileWatcher:
    def __init__(self, root: str, callback, recursive: bool = True, poll_interval: float = 0.5):
        self.root = os.path.abspath(root)
        self.callback = callback
        self.recursive = recursive
        self.poll_interval = poll_interval
        self._impl = None
        if _WATCHDOG_AVAILABLE:
            self._impl = _WatchdogImpl(self.root, self.callback, self.recursive)
        else:
            self._impl = _PollingImpl(self.root, self.callback, self.recursive, interval=poll_interval)

    @property
    def available(self):
        return True

    def start(self):
        self._impl.start()

    def stop(self):
        self._impl.stop()


class _WatchdogImpl:
    def __init__(self, root, callback, recursive):
        self.root = root
        self.callback = callback
        self.recursive = recursive
        self._observer = None
        self._running = False

    def start(self):
        if self._running:
            return
        handler = _Handler(self.callback)
        self._observer = Observer()
        self._observer.schedule(handler, self.root, recursive=self.recursive)
        self._observer.start()
        self._running = True
        logger.info(f"Watchdog FileWatcher started on {self.root}")

    def stop(self):
        if self._observer:
            try:
                self._observer.stop()
                self._observer.join(timeout=2)
            except Exception:
                pass
            self._observer = None
        self._running = False
        logger.info("Watchdog FileWatcher stopped")


class _PollingImpl:
    """Polling-based fallback watcher.

    Strategy:
    - One-time initial os.walk to build directory snapshot (dir -> (mtime, set(py_files))).
    - Periodically check each tracked directory's mtime; when changed, scan that directory
      with os.scandir to detect added/removed .py files, and call the callback for created/deleted.
    - When new subdirectories are discovered inside a changed dir, add them to the snapshot.

    This avoids repeated full os.walks: only directories whose mtime changed are rescanned.
    """

    def __init__(self, root, callback, recursive, interval: float = 0.5):
        self.root = root
        self.callback = callback
        self.recursive = recursive
        self.interval = interval
        self._thread = None
        self._running = False
        self._dir_snapshot = {}  # dirpath -> (mtime, set(filepaths))

    def _initial_scan(self):
        for dirpath, dirnames, filenames in os.walk(self.root):
            # skip hidden directories
            if '/.' in dirpath or '\\.' in dirpath:
                continue
            py_files = {os.path.join(dirpath, f) for f in filenames if f.endswith('.py')}
            try:
                m = os.path.getmtime(dirpath)
            except Exception:
                m = 0
            self._dir_snapshot[dirpath] = (m, py_files)

    def _poll_loop(self):
        while self._running:
            try:
                # iterate over a static list of dirs (we may add to snapshot during iteration)
                for dirpath in list(self._dir_snapshot.keys()):
                    try:
                        m = os.path.getmtime(dirpath)
                    except Exception:
                        # directory removed
                        prev = self._dir_snapshot.pop(dirpath, (None, set()))
                        _, prev_files = prev
                        for f in prev_files:
                            # if file removed, notify
                            if not os.path.exists(f):
                                try:
                                    self.callback('deleted', f)
                                except Exception:
                                    pass
                        continue

                    prev_m, prev_files = self._dir_snapshot.get(dirpath, (None, set()))
                    if m != prev_m:
                        # rescan directory
                        try:
                            entries = list(os.scandir(dirpath))
                        except Exception:
                            entries = []
                        current_py = {os.path.join(dirpath, e.name) for e in entries if e.is_file() and e.name.endswith('.py')}
                        added = current_py - prev_files
                        removed = prev_files - current_py
                        for f in added:
                            try:
                                self.callback('created', f)
                            except Exception:
                                pass
                        for f in removed:
                            try:
                                self.callback('deleted', f)
                            except Exception:
                                pass
                        # detect new subdirectories and add them
                        if self.recursive:
                            for e in entries:
                                if e.is_dir():
                                    sub = os.path.join(dirpath, e.name)
                                    if sub not in self._dir_snapshot:
                                        try:
                                            sm = os.path.getmtime(sub)
                                        except Exception:
                                            sm = 0
                                        try:
                                            sfiles = {os.path.join(sub, fn) for fn in os.listdir(sub) if fn.endswith('.py')}
                                        except Exception:
                                            sfiles = set()
                                        self._dir_snapshot[sub] = (sm, sfiles)
                        self._dir_snapshot[dirpath] = (m, current_py)
                time.sleep(self.interval)
            except Exception:
                time.sleep(self.interval)

    def start(self):
        if self._running:
            return
        # initial full scan
        self._initial_scan()
        self._running = True
        self._thread = threading.Thread(target=self._poll_loop, daemon=True)
        self._thread.start()
        logger.info(f"Polling FileWatcher started on {self.root}")

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=1)
        logger.info("Polling FileWatcher stopped")

# src/tools/memory_tools.py

import logging
import os
import pickle
from google.adk.memory import InMemoryMemoryService
from google.adk.tools import load_memory

# ============================================================
# PERSISTENT MEMORY WRAPPER
# ============================================================

class PersistentMemoryService(InMemoryMemoryService):
    def __init__(self, file_path: str = "local_memory.pkl"):
        super().__init__()
        self.file_path = file_path

        # Ensure internal list exists (compatibility with ADK versions)
        if not hasattr(self, "_sessions"):
            self._sessions = []

        self._load_from_disk()

    def _load_from_disk(self):
        """Load sessions from disk, handling empty/corrupt files."""
        if os.path.exists(self.file_path):
            if os.path.getsize(self.file_path) == 0:
                logging.info("Memory file %s is empty.", self.file_path)
                return

            try:
                with open(self.file_path, "rb") as f:
                    data = pickle.load(f)
                    if isinstance(data, list):
                        self._sessions = data
                        logging.info(
                            "Loaded %d sessions from disk.", len(self._sessions)
                        )
            except (EOFError, pickle.UnpicklingError):
                logging.warning("Memory file corrupt or unreadable. Starting fresh.")
                self._sessions = []
            except Exception as e:
                logging.warning("Failed to load memory: %s", e)

    def _save_to_disk(self):
        """Save current sessions to disk."""
        try:
            with open(self.file_path, "wb") as f:
                pickle.dump(self._sessions, f)
        except Exception as e:
            logging.warning("Failed to save memory: %s", e)

    # --- ASYNC METHOD (Runner uses this) ---
    async def add_session_to_memory(self, session):
        """
        Async override. The Runner usually awaits this method.
        """
        try:
            await super().add_session_to_memory(session)
        except Exception:
            # fallback if parent impl changes / fails
            if session not in self._sessions:
                self._sessions.append(session)

        self._save_to_disk()

    # --- SYNC HELPER (for CLI scripts like main.py) ---
    def add_session_to_memory_sync(self, session):
        if session not in self._sessions:
            self._sessions.append(session)
        self._save_to_disk()


logging.info("Initializing persistent local memory service.")
memory_service = PersistentMemoryService(file_path="local_memory.pkl")

# ============================================================
# MEMORY TOOL (used in pipeline: recruiter_preferences_tool)
# ============================================================

# `load_memory` is an ADK-provided tool that queries the memory service
# The Runner automatically wires it to `memory_service`.
recruiter_preferences_tool = load_memory

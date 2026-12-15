"""Reuses a model answer that passed every check when the same prompt comes again.

Why: a CPU-only server needs 10-20 s per answer (gemma3:4b writes ~10 tokens a second), and the prompts are built from
the user's data only, so the same data gives the same prompt and, at temperature 0.2, practically the same text. A
second click on "Koç açıklasın" or a page reload then answers at once.

Only answers that passed the checks are stored; a template answer (model down, rejected text) is never stored, so the
next request tries the model again. The key is a SHA-256 of model + prompts, so a changed score, factor or alert is a
new key: nothing stale can be served. Bounded in entries (oldest dropped first) and in time; a few hundred short
texts are well under a megabyte of RAM. In memory, per process: a restart empties it, which is fine for a cache.
"""

import hashlib
import threading
import time
from collections import OrderedDict
from typing import Callable

MAX_ENTRIES = 256


def answer_key(model: str, system: str, user: str, max_sentences: int | None) -> str:
    digest = hashlib.sha256()
    for part in (model, system, user, str(max_sentences or 0)):
        digest.update(part.encode("utf-8"))
        digest.update(b"\x00")  # separator: ("ab", "c") and ("a", "bc") must not collide
    return digest.hexdigest()


class AnswerCache:
    def __init__(self, max_entries: int = MAX_ENTRIES, clock: Callable[[], float] = time.monotonic):
        self._max = max_entries
        self._clock = clock
        self._items: OrderedDict[str, tuple[float, str]] = OrderedDict()  # key -> (expires at, text)
        # FastAPI runs the sync endpoints in a thread pool, and the Kafka worker writes from its own task
        self._lock = threading.Lock()

    def get(self, key: str) -> str | None:
        with self._lock:
            item = self._items.get(key)
            if item is None:
                return None
            expires, text = item
            if expires <= self._clock():
                del self._items[key]
                return None
            self._items.move_to_end(key)
            return text

    def put(self, key: str, text: str, ttl_seconds: float) -> None:
        if ttl_seconds <= 0:
            return
        with self._lock:
            self._items[key] = (self._clock() + ttl_seconds, text)
            self._items.move_to_end(key)
            while len(self._items) > self._max:
                self._items.popitem(last=False)

    def clear(self) -> None:
        with self._lock:
            self._items.clear()

    def __len__(self) -> int:
        return len(self._items)


ANSWERS = AnswerCache()

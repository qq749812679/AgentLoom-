from __future__ import annotations

import hashlib
import json
import time
import os
import shutil
from pathlib import Path
from typing import Any, Optional, Dict, Tuple
from dataclasses import dataclass
import threading


@dataclass
class CacheEntry:
    """Represents a cache entry with metadata"""
    data: bytes
    created_at: float
    last_accessed: float
    access_count: int
    size_bytes: int


class EnhancedDiskCache:
    """Enhanced disk cache with TTL, size limits, and LRU eviction"""

    def __init__(
        self,
        root: Path,
        max_size_mb: float = 1000,
        default_ttl_hours: float = 24,
        cleanup_interval_seconds: float = 3600
    ) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.default_ttl_seconds = default_ttl_hours * 3600
        self.cleanup_interval = cleanup_interval_seconds
        self.metadata_file = self.root / ".cache_metadata.json"
        self.metadata: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()
        self._last_cleanup = time.time()
        self._load_metadata()

    def _load_metadata(self) -> None:
        """Load cache metadata from disk"""
        if self.metadata_file.exists():
            try:
                with self.metadata_file.open("r") as f:
                    self.metadata = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.metadata = {}

    def _save_metadata(self) -> None:
        """Save cache metadata to disk"""
        with self.metadata_file.open("w") as f:
            json.dump(self.metadata, f, indent=2)

    def _hash_key(self, payload: Dict[str, Any]) -> str:
        """Generate hash key from payload"""
        dumped = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(dumped.encode("utf-8")).hexdigest()[:16]

    def _get_cache_path(self, namespace: str, key_hash: str) -> Path:
        """Get the file path for a cache entry"""
        ns_dir = self.root / namespace
        ns_dir.mkdir(parents=True, exist_ok=True)
        return ns_dir / f"{key_hash}.bin"

    def _should_cleanup(self) -> bool:
        """Check if cleanup is needed"""
        return time.time() - self._last_cleanup > self.cleanup_interval

    def _cleanup_expired(self) -> None:
        """Remove expired cache entries"""
        current_time = time.time()
        expired_keys = []

        for key, meta in self.metadata.items():
            if current_time - meta["created_at"] > meta.get("ttl", self.default_ttl_seconds):
                expired_keys.append(key)

        for key in expired_keys:
            self._remove_entry(key)

        self._last_cleanup = current_time

    def _check_size_limit(self) -> None:
        """Enforce size limit using LRU eviction"""
        total_size = sum(meta["size_bytes"] for meta in self.metadata.values())

        if total_size > self.max_size_bytes:
            # Sort by last accessed time (LRU)
            sorted_entries = sorted(
                self.metadata.items(),
                key=lambda x: x[1]["last_accessed"]
            )

            # Remove oldest entries until under limit
            while total_size > self.max_size_bytes * 0.9:  # Keep 10% buffer
                if not sorted_entries:
                    break

                key, meta = sorted_entries.pop(0)
                total_size -= meta["size_bytes"]
                self._remove_entry(key)

    def _remove_entry(self, key: str) -> None:
        """Remove a cache entry"""
        if key in self.metadata:
            namespace, key_hash = key.split("/", 1)
            cache_path = self._get_cache_path(namespace, key_hash)

            if cache_path.exists():
                cache_path.unlink()

            del self.metadata[key]

    def get(
        self,
        namespace: str,
        payload: Dict[str, Any],
        ttl_hours: Optional[float] = None
    ) -> Optional[bytes]:
        """Retrieve data from cache if it exists and is not expired"""
        with self._lock:
            if self._should_cleanup():
                self._cleanup_expired()

            key_hash = self._hash_key(payload)
            cache_key = f"{namespace}/{key_hash}"

            if cache_key not in self.metadata:
                return None

            meta = self.metadata[cache_key]
            current_time = time.time()

            # Check if expired
            ttl = meta.get("ttl", self.default_ttl_seconds)
            if current_time - meta["created_at"] > ttl:
                self._remove_entry(cache_key)
                return None

            # Update access metadata
            meta["last_accessed"] = current_time
            meta["access_count"] += 1

            cache_path = self._get_cache_path(namespace, key_hash)
            if not cache_path.exists():
                # Metadata exists but file doesn't - clean up
                del self.metadata[cache_key]
                return None

            try:
                data = cache_path.read_bytes()
                self._save_metadata()
                return data
            except IOError:
                return None

    def put(
        self,
        namespace: str,
        payload: Dict[str, Any],
        data: bytes,
        ttl_hours: Optional[float] = None
    ) -> Path:
        """Store data in cache with optional TTL"""
        with self._lock:
            key_hash = self._hash_key(payload)
            cache_key = f"{namespace}/{key_hash}"
            cache_path = self._get_cache_path(namespace, key_hash)

            # Write data to disk
            cache_path.write_bytes(data)

            # Update metadata
            current_time = time.time()
            ttl_seconds = (ttl_hours * 3600) if ttl_hours else self.default_ttl_seconds

            self.metadata[cache_key] = {
                "created_at": current_time,
                "last_accessed": current_time,
                "access_count": 0,
                "size_bytes": len(data),
                "ttl": ttl_seconds,
                "namespace": namespace,
                "key_hash": key_hash
            }

            # Enforce size limit
            self._check_size_limit()
            self._save_metadata()

            return cache_path

    def exists(self, namespace: str, payload: Dict[str, Any]) -> bool:
        """Check if valid cache entry exists"""
        return self.get(namespace, payload) is not None

    def clear_namespace(self, namespace: str) -> int:
        """Clear all entries in a namespace"""
        with self._lock:
            count = 0
            keys_to_remove = [
                key for key in self.metadata.keys()
                if key.startswith(f"{namespace}/")
            ]

            for key in keys_to_remove:
                self._remove_entry(key)
                count += 1

            self._save_metadata()
            return count

    def clear_all(self) -> None:
        """Clear entire cache"""
        with self._lock:
            # Remove all cache files
            for namespace_dir in self.root.iterdir():
                if namespace_dir.is_dir() and namespace_dir.name != ".":
                    shutil.rmtree(namespace_dir)

            # Clear metadata
            self.metadata = {}
            self._save_metadata()

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self._lock:
            total_entries = len(self.metadata)
            total_size = sum(meta["size_bytes"] for meta in self.metadata.values())
            avg_access_count = (
                sum(meta["access_count"] for meta in self.metadata.values()) / total_entries
                if total_entries > 0 else 0
            )

            namespace_stats = {}
            for key, meta in self.metadata.items():
                namespace = meta["namespace"]
                if namespace not in namespace_stats:
                    namespace_stats[namespace] = {
                        "entries": 0,
                        "size_bytes": 0
                    }
                namespace_stats[namespace]["entries"] += 1
                namespace_stats[namespace]["size_bytes"] += meta["size_bytes"]

            return {
                "total_entries": total_entries,
                "total_size_mb": total_size / (1024 * 1024),
                "max_size_mb": self.max_size_bytes / (1024 * 1024),
                "usage_percent": (total_size / self.max_size_bytes * 100) if self.max_size_bytes > 0 else 0,
                "avg_access_count": avg_access_count,
                "default_ttl_hours": self.default_ttl_seconds / 3600,
                "namespaces": namespace_stats
            }

    def optimize(self) -> Dict[str, Any]:
        """Optimize cache by removing rarely used entries"""
        with self._lock:
            initial_stats = self.get_stats()

            # Remove entries accessed less than twice
            low_access_keys = [
                key for key, meta in self.metadata.items()
                if meta["access_count"] < 2
            ]

            for key in low_access_keys:
                self._remove_entry(key)

            # Force cleanup of expired entries
            self._cleanup_expired()

            # Compact metadata
            self._save_metadata()

            final_stats = self.get_stats()

            return {
                "removed_entries": initial_stats["total_entries"] - final_stats["total_entries"],
                "freed_mb": initial_stats["total_size_mb"] - final_stats["total_size_mb"],
                "initial_stats": initial_stats,
                "final_stats": final_stats
            }
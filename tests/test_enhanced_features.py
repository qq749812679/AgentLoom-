import unittest
import tempfile
import shutil
import json
import time
import threading
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from mscen.core.enhanced_cache import EnhancedDiskCache, CacheEntry
from mscen.tasks.queue import TaskQueue, TaskStatus, Task
from mscen.agents.feedback_learner import FeedbackLearner, FeedbackEntry
from mscen.agents.orchestrator import SafetyAgent
from mscen.core.logger import JsonlLogger


class TestEnhancedCache(unittest.TestCase):
    """Test the enhanced disk cache functionality"""

    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.cache = EnhancedDiskCache(
            Path(self.temp_dir),
            max_size_mb=10,
            default_ttl_hours=1
        )

    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_basic_cache_operations(self):
        """Test basic put and get operations"""
        payload = {"key": "value", "number": 42}
        data = b"test data"

        # Test put
        path = self.cache.put("test_namespace", payload, data)
        self.assertTrue(path.exists())

        # Test get
        retrieved = self.cache.get("test_namespace", payload)
        self.assertEqual(retrieved, data)

    def test_cache_expiry(self):
        """Test TTL expiry functionality"""
        payload = {"key": "expiry_test"}
        data = b"expiring data"

        # Put with very short TTL (0.00001 hours = 0.036 seconds)
        self.cache.put("test", payload, data, ttl_hours=0.00001)

        # Should exist immediately
        self.assertIsNotNone(self.cache.get("test", payload))

        # Wait for expiry
        time.sleep(0.1)

        # Should be expired now
        self.assertIsNone(self.cache.get("test", payload))

    def test_size_limit_enforcement(self):
        """Test cache size limit with LRU eviction"""
        # Create cache with 1MB limit
        small_cache = EnhancedDiskCache(
            Path(self.temp_dir) / "small",
            max_size_mb=1
        )

        # Add entries that exceed the limit
        large_data = b"x" * 500000  # 500KB each
        for i in range(5):
            payload = {"id": i}
            small_cache.put("test", payload, large_data)
            time.sleep(0.01)  # Ensure different timestamps

        # Check that old entries were evicted
        stats = small_cache.get_stats()
        self.assertLess(stats["total_size_mb"], 1.0)

    def test_namespace_operations(self):
        """Test namespace-specific operations"""
        data = b"namespace test"

        # Add entries to different namespaces
        for ns in ["ns1", "ns2", "ns3"]:
            for i in range(3):
                self.cache.put(ns, {"id": i}, data)

        # Clear one namespace
        removed = self.cache.clear_namespace("ns2")
        self.assertEqual(removed, 3)

        # Check that other namespaces are intact
        self.assertIsNotNone(self.cache.get("ns1", {"id": 0}))
        self.assertIsNone(self.cache.get("ns2", {"id": 0}))
        self.assertIsNotNone(self.cache.get("ns3", {"id": 0}))

    def test_cache_statistics(self):
        """Test cache statistics generation"""
        # Add some entries
        for i in range(5):
            self.cache.put("stats_test", {"id": i}, b"data" * i)

        stats = self.cache.get_stats()

        self.assertEqual(stats["total_entries"], 5)
        self.assertIn("total_size_mb", stats)
        self.assertIn("usage_percent", stats)
        self.assertIn("namespaces", stats)
        self.assertIn("stats_test", stats["namespaces"])


class TestTaskQueue(unittest.TestCase):
    """Test the thread-safe task queue"""

    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.queue = TaskQueue(Path(self.temp_dir))

    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_task_submission(self):
        """Test task submission and retrieval"""
        task = self.queue.submit("test_task", {"param": "value"})

        self.assertIsNotNone(task)
        self.assertEqual(task.kind, "test_task")
        self.assertEqual(task.status, TaskStatus.PENDING)
        self.assertEqual(task.params["param"], "value")

    def test_task_status_updates(self):
        """Test task status transitions"""
        task = self.queue.submit("status_test", {})

        # Update to running
        self.queue.update(task.id, status=TaskStatus.RUNNING)
        updated = self.queue.get(task.id)
        self.assertEqual(updated.status, TaskStatus.RUNNING)

        # Pause the task
        self.queue.pause(task.id)
        paused = self.queue.get(task.id)
        self.assertEqual(paused.status, TaskStatus.PAUSED)

        # Resume the task
        self.queue.resume(task.id)
        resumed = self.queue.get(task.id)
        self.assertEqual(resumed.status, TaskStatus.PENDING)

    def test_concurrent_access(self):
        """Test thread-safe concurrent operations"""
        results = []
        errors = []

        def worker(worker_id):
            try:
                for i in range(10):
                    task = self.queue.submit(f"worker_{worker_id}", {"iteration": i})
                    results.append(task.id)
                    self.queue.update(task.id, progress=i * 10)
            except Exception as e:
                errors.append(str(e))

        # Create multiple threads
        threads = []
        for i in range(5):
            t = threading.Thread(target=worker, args=(i,))
            threads.append(t)
            t.start()

        # Wait for all threads to complete
        for t in threads:
            t.join()

        # Check results
        self.assertEqual(len(errors), 0, f"Errors occurred: {errors}")
        self.assertEqual(len(results), 50)  # 5 workers * 10 tasks each

        # Verify all tasks were created
        all_tasks = self.queue.list()
        self.assertEqual(len(all_tasks), 50)

    def test_task_persistence(self):
        """Test task queue persistence across restarts"""
        # Create some tasks
        task1 = self.queue.submit("persist_test", {"id": 1})
        task2 = self.queue.submit("persist_test", {"id": 2})
        self.queue.update(task1.id, status=TaskStatus.COMPLETED)
        self.queue.update(task2.id, status=TaskStatus.RUNNING, progress=50.0)

        # Create new queue instance (simulating restart)
        new_queue = TaskQueue(Path(self.temp_dir))

        # Check that tasks are loaded correctly
        loaded_task1 = new_queue.get(task1.id)
        loaded_task2 = new_queue.get(task2.id)

        self.assertEqual(loaded_task1.status, TaskStatus.COMPLETED)
        self.assertEqual(loaded_task2.status, TaskStatus.RUNNING)
        self.assertEqual(loaded_task2.progress, 50.0)


class TestFeedbackLearner(unittest.TestCase):
    """Test the feedback learning system"""

    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.learner = FeedbackLearner(Path(self.temp_dir))

    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_feedback_recording(self):
        """Test feedback entry recording"""
        entry = FeedbackEntry(
            user_input="test input",
            system_output={"result": "test output"},
            rating=5,
            comments="Great!",
            timestamp="2024-01-01T00:00:00"
        )

        self.learner.record_feedback(entry)

        # Verify file was created
        feedback_file = Path(self.temp_dir) / "feedback_data.jsonl"
        self.assertTrue(feedback_file.exists())

        # Verify content
        with feedback_file.open("r") as f:
            data = json.loads(f.readline())
            self.assertEqual(data["rating"], 5)
            self.assertEqual(data["comments"], "Great!")

    def test_feedback_statistics(self):
        """Test feedback statistics calculation"""
        # Add feedback entries with various ratings
        for rating in [1, 2, 3, 4, 5, 5, 4, 3]:
            entry = FeedbackEntry(
                user_input=f"input_{rating}",
                system_output={},
                rating=rating,
                comments="",
                timestamp=""
            )
            self.learner.record_feedback(entry)

        stats = self.learner.get_feedback_stats()

        self.assertEqual(stats["total"], 8)
        self.assertAlmostEqual(stats["avg_rating"], 3.375, places=2)
        self.assertEqual(stats["rating_distribution"][5], 2)
        self.assertEqual(stats["rating_distribution"][1], 1)

    def test_pattern_suggestions(self):
        """Test successful pattern matching and suggestions"""
        # Add successful patterns
        for i in range(3):
            entry = FeedbackEntry(
                user_input="generate image of sunset",
                system_output={"type": "image", "theme": "sunset"},
                rating=5,
                comments="Perfect sunset image",
                timestamp=""
            )
            self.learner.record_feedback(entry)

        # Test suggestions for similar input
        suggestions = self.learner.suggest_improvements("create sunset picture")

        self.assertGreater(len(suggestions["suggestions"]), 0)
        self.assertGreater(suggestions["confidence"], 0)


class TestSafetyAgent(unittest.TestCase):
    """Test the enhanced safety agent"""

    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = JsonlLogger(Path(self.temp_dir), name="test")
        self.safety = SafetyAgent(self.logger)

    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_valid_input(self):
        """Test that valid input passes safety checks"""
        valid_inputs = [
            "Create a beautiful sunset image",
            "Generate relaxing music",
            "Design a cozy room lighting"
        ]

        for text in valid_inputs:
            self.assertTrue(self.safety.check_text(text), f"Failed for: {text}")

    def test_banned_keywords(self):
        """Test that banned keywords are rejected"""
        banned_inputs = [
            "包含仇恨的内容",
            "暴恐相关",
            "成人内容"
        ]

        for text in banned_inputs:
            self.assertFalse(self.safety.check_text(text), f"Should reject: {text}")

    def test_input_validation(self):
        """Test various input validation scenarios"""
        # Empty input
        self.assertFalse(self.safety.check_text(""))
        self.assertFalse(self.safety.check_text(None))

        # Too long input
        long_text = "a" * 10000
        self.assertFalse(self.safety.check_text(long_text))

    def test_injection_prevention(self):
        """Test prevention of injection attacks"""
        dangerous_inputs = [
            "<script>alert('xss')</script>",
            "javascript:void(0)",
            "'; DROP TABLE users; --",
            "eval(malicious_code)",
            "__import__('os').system('rm -rf /')"
        ]

        for text in dangerous_inputs:
            self.assertFalse(self.safety.check_text(text), f"Should reject: {text}")

    def test_case_insensitive_checking(self):
        """Test that checks are case-insensitive"""
        variations = [
            "包含仇恨的内容",
            "包含仇恨的内容".upper(),
            "<SCRIPT>alert('test')</SCRIPT>",
            "JAVASCRIPT:alert()"
        ]

        for text in variations:
            self.assertFalse(self.safety.check_text(text), f"Should reject: {text}")


class TestIntegration(unittest.TestCase):
    """Integration tests for the system"""

    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_cache_with_queue_integration(self):
        """Test cache and queue working together"""
        cache = EnhancedDiskCache(Path(self.temp_dir) / "cache")
        queue = TaskQueue(Path(self.temp_dir) / "queue")

        # Submit a task
        task = queue.submit("process_data", {"data": "test"})

        # Cache the task result
        result = b"processed_result"
        cache.put("task_results", {"task_id": task.id}, result)

        # Update task status
        queue.update(task.id, status=TaskStatus.COMPLETED)

        # Verify integration
        cached_result = cache.get("task_results", {"task_id": task.id})
        self.assertEqual(cached_result, result)

        completed_task = queue.get(task.id)
        self.assertEqual(completed_task.status, TaskStatus.COMPLETED)


def run_tests():
    """Run all tests with verbose output"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestEnhancedCache))
    suite.addTests(loader.loadTestsFromTestCase(TestTaskQueue))
    suite.addTests(loader.loadTestsFromTestCase(TestFeedbackLearner))
    suite.addTests(loader.loadTestsFromTestCase(TestSafetyAgent))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Return success status
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
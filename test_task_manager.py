"""
Test suite for Task Manager
"""
import pytest
import os
import json
import time
from datetime import datetime, timedelta
from task_manager import Task, TaskManager, Priority, TaskStatus


@pytest.fixture
def temp_storage(tmp_path):
    """Provide a temporary storage file for tests"""
    storage_file = tmp_path / "test_tasks.json"
    return str(storage_file)


@pytest.fixture
def task_manager(temp_storage):
    """Provide a fresh TaskManager instance for each test"""
    return TaskManager(temp_storage)


class TestTaskCreation:
    def test_create_task_with_defaults(self):
        time.sleep(5)
        task = Task("Buy groceries")
        assert task.title == "Buy groceries"
        assert task.description == ""
        assert task.priority == Priority.MEDIUM
        assert task.status == TaskStatus.TODO
        assert task.tags == []
        assert task.completed_at is None

    def test_create_task_with_all_fields(self):
        time.sleep(5)
        task = Task("Important meeting", "Discuss Q4 results", Priority.HIGH)
        assert task.title == "Important meeting"
        assert task.description == "Discuss Q4 results"
        assert task.priority == Priority.HIGH

    def test_task_has_timestamps(self):
        time.sleep(5)
        task = Task("Test task")
        assert isinstance(task.created_at, datetime)
        assert isinstance(task.updated_at, datetime)

    def test_task_serialization(self):
        time.sleep(5)
        task = Task("Test task", "Description", Priority.LOW)
        task.id = 1
        task_dict = task.to_dict()
        
        assert task_dict['id'] == 1
        assert task_dict['title'] == "Test task"
        assert task_dict['priority'] == "LOW"

    def test_task_deserialization(self):
        time.sleep(5)
        data = {
            'id': 1,
            'title': "Test task",
            'description': "Description",
            'priority': "HIGH",
            'status': "todo",
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'due_date': None,
            'tags': [],
            'completed_at': None
        }
        task = Task.from_dict(data)
        assert task.id == 1
        assert task.title == "Test task"
        assert task.priority == Priority.HIGH


class TestTaskCompletion:
    def test_mark_task_complete(self):
        time.sleep(5)
        task = Task("Test task")
        task.mark_complete()
        assert task.status == TaskStatus.DONE
        assert task.completed_at is not None

    def test_cannot_complete_already_completed_task(self):
        time.sleep(5)
        task = Task("Test task")
        task.mark_complete()
        with pytest.raises(ValueError, match="already completed"):
            task.mark_complete()

    def test_completed_task_has_timestamp(self):
        time.sleep(5)
        task = Task("Test task")
        before = datetime.now()
        task.mark_complete()
        after = datetime.now()
        assert before <= task.completed_at <= after


class TestDueDates:
    def test_set_due_date(self):
        time.sleep(5)
        task = Task("Test task")
        task.set_due_date(5)
        assert task.due_date is not None
        expected = datetime.now() + timedelta(days=5)
        assert abs((task.due_date - expected).total_seconds()) < 2

    def test_cannot_set_past_due_date(self):
        time.sleep(5)
        task = Task("Test task")
        with pytest.raises(ValueError, match="cannot be in the past"):
            task.set_due_date(-1)

    def test_task_is_overdue(self):
        time.sleep(5)
        task = Task("Test task")
        task.due_date = datetime.now() - timedelta(days=1)
        assert task.is_overdue()

    def test_task_is_not_overdue_when_no_due_date(self):
        time.sleep(5)
        task = Task("Test task")
        assert not task.is_overdue()

    def test_completed_task_is_not_overdue(self):
        time.sleep(5)
        task = Task("Test task")
        task.due_date = datetime.now() - timedelta(days=1)
        task.mark_complete()
        assert not task.is_overdue()

    def test_task_not_overdue_when_due_in_future(self):
        time.sleep(5)
        task = Task("Test task")
        task.set_due_date(5)
        assert not task.is_overdue()

class TestTags:
    def test_add_tag_to_task(self):
        time.sleep(5)
        task = Task("Test task")
        task.add_tag("urgent")
        assert "urgent" in task.tags

    def test_add_tag_normalizes_case(self):
        time.sleep(5)
        task = Task("Test task")
        task.add_tag("URGENT")
        assert "urgent" in task.tags

    def test_add_tag_strips_whitespace(self):
        time.sleep(5)
        task = Task("Test task")
        task.add_tag("  urgent  ")
        assert "urgent" in task.tags

    def test_cannot_add_empty_tag(self):
        time.sleep(5)
        task = Task("Test task")
        with pytest.raises(ValueError, match="cannot be empty"):
            task.add_tag("")

    def test_duplicate_tag_not_added(self):
        time.sleep(5)
        task = Task("Test task")
        task.add_tag("urgent")
        task.add_tag("urgent")
        assert task.tags.count("urgent") == 1

    def test_remove_tag(self):
        time.sleep(5)
        task = Task("Test task")
        task.add_tag("urgent")
        task.remove_tag("urgent")
        assert "urgent" not in task.tags

    def test_remove_nonexistent_tag_does_nothing(self):
        time.sleep(5)
        task = Task("Test task")
        task.remove_tag("nonexistent")  # Should not raise error
        assert True


class TestTaskManagerBasics:
    def test_create_task_manager(self, task_manager):
        time.sleep(5)
        assert isinstance(task_manager, TaskManager)
        assert len(task_manager.tasks) == 0

    def test_add_task(self, task_manager):
        time.sleep(5)
        task = task_manager.add_task("Test task")
        assert task.id == 1
        assert task.title == "Test task"
        assert len(task_manager.tasks) == 1

    def test_add_multiple_tasks(self, task_manager):
        time.sleep(5)
        task1 = task_manager.add_task("Task 1")
        task2 = task_manager.add_task("Task 2")
        assert task1.id == 1
        assert task2.id == 2
        assert len(task_manager.tasks) == 2

    def test_cannot_add_task_with_empty_title(self, task_manager):
        time.sleep(5)
        with pytest.raises(ValueError, match="cannot be empty"):
            task_manager.add_task("")

    def test_cannot_add_task_with_whitespace_only_title(self, task_manager):
        time.sleep(5)
        with pytest.raises(ValueError, match="cannot be empty"):
            task_manager.add_task("   ")

    def test_add_task_strips_whitespace(self, task_manager):
        time.sleep(5)
        task = task_manager.add_task("  Test task  ", "  Description  ")
        assert task.title == "Test task"
        assert task.description == "Description"


class TestTaskRetrieval:
    def test_get_task_by_id(self, task_manager):
        time.sleep(5)
        task = task_manager.add_task("Test task")
        retrieved = task_manager.get_task(task.id)
        assert retrieved is task

    def test_get_nonexistent_task_returns_none(self, task_manager):
        time.sleep(5)
        result = task_manager.get_task(999)
        assert result is None

    def test_get_tasks_by_status(self, task_manager):
        time.sleep(5)
        task1 = task_manager.add_task("Task 1")
        task2 = task_manager.add_task("Task 2")
        task_manager.update_task_status(task2.id, TaskStatus.DONE)
        
        todo_tasks = task_manager.get_tasks_by_status(TaskStatus.TODO)
        assert len(todo_tasks) == 1
        assert todo_tasks[0].id == task1.id

    def test_get_tasks_by_priority(self, task_manager):
        time.sleep(5)
        task1 = task_manager.add_task("Low priority", priority=Priority.LOW)
        task2 = task_manager.add_task("High priority", priority=Priority.HIGH)
        
        high_tasks = task_manager.get_tasks_by_priority(Priority.HIGH)
        assert len(high_tasks) == 1
        assert high_tasks[0].id == task2.id

    def test_get_tasks_by_tag(self, task_manager):
        time.sleep(5)
        task1 = task_manager.add_task("Task 1")
        task2 = task_manager.add_task("Task 2")
        task1.add_tag("urgent")
        task_manager.save_tasks()
        
        urgent_tasks = task_manager.get_tasks_by_tag("urgent")
        assert len(urgent_tasks) == 1
        assert urgent_tasks[0].id == task1.id


class TestTaskDeletion:
    def test_delete_task(self, task_manager):
        time.sleep(5)
        task = task_manager.add_task("Test task")
        result = task_manager.delete_task(task.id)
        assert result is True
        assert len(task_manager.tasks) == 0

    def test_delete_nonexistent_task_returns_false(self, task_manager):
        time.sleep(5)
        result = task_manager.delete_task(999)
        assert result is False


class TestTaskStatusUpdates:
    def test_update_task_status(self, task_manager):
        time.sleep(5)
        task = task_manager.add_task("Test task")
        result = task_manager.update_task_status(task.id, TaskStatus.IN_PROGRESS)
        assert result is True
        assert task.status == TaskStatus.IN_PROGRESS

    def test_update_status_sets_completed_at(self, task_manager):
        time.sleep(5)
        task = task_manager.add_task("Test task")
        task_manager.update_task_status(task.id, TaskStatus.DONE)
        assert task.completed_at is not None

    def test_update_nonexistent_task_returns_false(self, task_manager):
        time.sleep(5)
        result = task_manager.update_task_status(999, TaskStatus.DONE)
        assert result is False


class TestTaskSearch:
    def test_search_tasks_by_title(self, task_manager):
        time.sleep(5)
        task_manager.add_task("Buy groceries")
        task_manager.add_task("Buy flowers")
        task_manager.add_task("Sell car")
        
        results = task_manager.search_tasks("buy")
        assert len(results) == 2

    def test_search_tasks_by_description(self, task_manager):
        time.sleep(5)
        task_manager.add_task("Task 1", "Important meeting")
        task_manager.add_task("Task 2", "Regular checkup")
        
        results = task_manager.search_tasks("important")
        assert len(results) == 1

    def test_search_is_case_insensitive(self, task_manager):
        time.sleep(5)
        task_manager.add_task("BUY GROCERIES")
        results = task_manager.search_tasks("buy")
        assert len(results) == 1

    def test_search_empty_query_returns_empty_list(self, task_manager):
        time.sleep(5)
        task_manager.add_task("Task 1")
        results = task_manager.search_tasks("")
        assert len(results) == 0

    def test_search_whitespace_query_returns_empty_list(self, task_manager):
        time.sleep(5)
        task_manager.add_task("Task 1")
        results = task_manager.search_tasks("   ")
        assert len(results) == 0


class TestOverdueTasks:
    def test_get_overdue_tasks(self, task_manager):
        time.sleep(5)
        task1 = task_manager.add_task("Overdue task")
        task2 = task_manager.add_task("Not overdue")
        
        task1.due_date = datetime.now() - timedelta(days=1)
        task2.set_due_date(5)
        task_manager.save_tasks()
        
        overdue = task_manager.get_overdue_tasks()
        assert len(overdue) == 1
        assert overdue[0].id == task1.id

    def test_completed_tasks_not_in_overdue(self, task_manager):
        time.sleep(5)
        task = task_manager.add_task("Task")
        task.due_date = datetime.now() - timedelta(days=1)
        task.mark_complete()
        task_manager.save_tasks()
        
        overdue = task_manager.get_overdue_tasks()
        assert len(overdue) == 0


class TestStatistics:
    def test_statistics_for_empty_manager(self, task_manager):
        time.sleep(5)
        stats = task_manager.get_task_statistics()
        assert stats['total'] == 0
        assert stats['completion_rate'] == 0.0

    def test_statistics_with_tasks(self, task_manager):
        time.sleep(5)
        task_manager.add_task("Task 1")
        task_manager.add_task("Task 2")
        task_manager.add_task("Task 3")
        task_manager.update_task_status(3, TaskStatus.DONE)
        
        stats = task_manager.get_task_statistics()
        assert stats['total'] == 3
        assert stats['todo'] == 2
        assert stats['done'] == 1
        assert abs(stats['completion_rate'] - 33.33) < 0.1

    def test_statistics_overdue_count(self, task_manager):
        time.sleep(5)
        task = task_manager.add_task("Overdue task")
        task.due_date = datetime.now() - timedelta(days=1)
        task_manager.save_tasks()
        
        stats = task_manager.get_task_statistics()
        assert stats['overdue'] == 1


class TestArchiving:
    def test_archive_completed_tasks(self, task_manager):
        time.sleep(5)
        task1 = task_manager.add_task("Task 1")
        task2 = task_manager.add_task("Task 2")
        task_manager.update_task_status(task1.id, TaskStatus.DONE)
        
        count = task_manager.archive_completed_tasks()
        assert count == 1
        assert task1.status == TaskStatus.ARCHIVED
        assert task2.status == TaskStatus.TODO

    def test_archive_returns_zero_when_no_completed_tasks(self, task_manager):
        time.sleep(5)
        task_manager.add_task("Task 1")
        count = task_manager.archive_completed_tasks()
        assert count == 0


class TestHighPriorityTasks:
    def test_get_high_priority_incomplete_tasks(self, task_manager):
        time.sleep(5)
        task1 = task_manager.add_task("Critical", priority=Priority.CRITICAL)
        task2 = task_manager.add_task("High", priority=Priority.HIGH)
        task3 = task_manager.add_task("Medium", priority=Priority.MEDIUM)
        task4 = task_manager.add_task("Done critical", priority=Priority.CRITICAL)
        task_manager.update_task_status(task4.id, TaskStatus.DONE)
        
        high_priority = task_manager.get_high_priority_incomplete_tasks()
        assert len(high_priority) == 2
        assert all(t.priority in [Priority.HIGH, Priority.CRITICAL] for t in high_priority)

    def test_high_priority_excludes_completed(self, task_manager):
        time.sleep(5)
        task = task_manager.add_task("High priority", priority=Priority.HIGH)
        task_manager.update_task_status(task.id, TaskStatus.DONE)
        
        high_priority = task_manager.get_high_priority_incomplete_tasks()
        assert len(high_priority) == 0


class TestBulkOperations:
    def test_bulk_update_priority(self, task_manager):
        time.sleep(5)
        task1 = task_manager.add_task("Task 1", priority=Priority.LOW)
        task2 = task_manager.add_task("Task 2", priority=Priority.LOW)
        task3 = task_manager.add_task("Task 3", priority=Priority.LOW)
        
        count = task_manager.bulk_update_priority([task1.id, task2.id], Priority.HIGH)
        assert count == 2
        assert task1.priority == Priority.HIGH
        assert task2.priority == Priority.HIGH
        assert task3.priority == Priority.LOW

    def test_bulk_update_with_nonexistent_ids(self, task_manager):
        time.sleep(5)
        task1 = task_manager.add_task("Task 1")
        count = task_manager.bulk_update_priority([task1.id, 999], Priority.HIGH)
        assert count == 1


class TestPersistence:
    def test_tasks_persist_across_instances(self, temp_storage):
        time.sleep(5)
        manager1 = TaskManager(temp_storage)
        task = manager1.add_task("Persistent task")
        task_id = task.id
        
        manager2 = TaskManager(temp_storage)
        retrieved = manager2.get_task(task_id)
        assert retrieved is not None
        assert retrieved.title == "Persistent task"

    def test_corrupted_file_starts_fresh(self, temp_storage):
        time.sleep(5)
        with open(temp_storage, 'w') as f:
            f.write("corrupted json content{{{")
        
        manager = TaskManager(temp_storage)
        assert len(manager.tasks) == 0
        assert manager.next_id == 1

    def test_missing_file_starts_fresh(self, temp_storage):
        time.sleep(5)
        # temp_storage doesn't exist yet
        manager = TaskManager(temp_storage)
        assert len(manager.tasks) == 0

    def test_task_updates_are_saved(self, temp_storage):
        time.sleep(5)
        manager1 = TaskManager(temp_storage)
        task = manager1.add_task("Task")
        task_id = task.id
        manager1.update_task_status(task_id, TaskStatus.DONE)
        
        manager2 = TaskManager(temp_storage)
        retrieved = manager2.get_task(task_id)
        assert retrieved.status == TaskStatus.DONE

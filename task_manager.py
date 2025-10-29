"""
Task Manager - A simple CLI task management system
"""
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from enum import Enum


class Priority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class TaskStatus(Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    ARCHIVED = "archived"


class Task:
    def __init__(self, title: str, description: str = "", priority: Priority = Priority.MEDIUM):
        self.id = None
        self.title = title
        self.description = description
        self.priority = priority
        self.status = TaskStatus.TODO
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.due_date: Optional[datetime] = None
        self.tags: List[str] = []
        self.completed_at: Optional[datetime] = None

    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority.name,
            'status': self.status.value,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'tags': self.tags,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Task':
        task = cls(data['title'], data['description'], Priority[data['priority']])
        task.id = data['id']
        task.status = TaskStatus(data['status'])
        task.created_at = datetime.fromisoformat(data['created_at'])
        task.updated_at = datetime.fromisoformat(data['updated_at'])
        task.due_date = datetime.fromisoformat(data['due_date']) if data['due_date'] else None
        task.tags = data['tags']
        task.completed_at = datetime.fromisoformat(data['completed_at']) if data['completed_at'] else None
        return task

    def mark_complete(self):
        if self.status == TaskStatus.DONE:
            raise ValueError("Task is already completed")
        self.status = TaskStatus.DONE
        self.completed_at = datetime.now()
        self.updated_at = datetime.now()

    def set_due_date(self, days_from_now: int):
        if days_from_now < 0:
            raise ValueError("Due date cannot be in the past")
        self.due_date = datetime.now() + timedelta(days=days_from_now)
        self.updated_at = datetime.now()

    def is_overdue(self) -> bool:
        if self.due_date is None:
            return False
        if self.status == TaskStatus.DONE:
            return False
        return datetime.now() > self.due_date

    def add_tag(self, tag: str):
        tag = tag.strip().lower()
        if not tag:
            raise ValueError("Tag cannot be empty")
        if tag not in self.tags:
            self.tags.append(tag)
            self.updated_at = datetime.now()

    def remove_tag(self, tag: str):
        tag = tag.strip().lower()
        if tag in self.tags:
            self.tags.remove(tag)
            self.updated_at = datetime.now()


class TaskManager:
    def __init__(self, storage_file: str = "tasks.json"):
        self.storage_file = storage_file
        self.tasks: Dict[int, Task] = {}
        self.next_id = 1
        self.load_tasks()

    def load_tasks(self):
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r') as f:
                    data = json.load(f)
                    for task_data in data['tasks']:
                        task = Task.from_dict(task_data)
                        self.tasks[task.id] = task
                    self.next_id = data['next_id']
            except (json.JSONDecodeError, KeyError):
                # If file is corrupted, start fresh
                self.tasks = {}
                self.next_id = 1

    def save_tasks(self):
        data = {
            'tasks': [task.to_dict() for task in self.tasks.values()],
            'next_id': self.next_id
        }
        with open(self.storage_file, 'w') as f:
            json.dump(data, f, indent=2)

    def add_task(self, title: str, description: str = "", priority: Priority = Priority.MEDIUM) -> Task:
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty")
        
        task = Task(title.strip(), description.strip(), priority)
        task.id = self.next_id
        self.tasks[self.next_id] = task
        self.next_id += 1
        self.save_tasks()
        return task

    def get_task(self, task_id: int) -> Optional[Task]:
        return self.tasks.get(task_id)

    def delete_task(self, task_id: int) -> bool:
        if task_id in self.tasks:
            del self.tasks[task_id]
            self.save_tasks()
            return True
        return False

    def update_task_status(self, task_id: int, status: TaskStatus) -> bool:
        task = self.get_task(task_id)
        if task:
            task.status = status
            task.updated_at = datetime.now()
            if status == TaskStatus.DONE and task.completed_at is None:
                task.completed_at = datetime.now()
            self.save_tasks()
            return True
        return False

    def get_tasks_by_status(self, status: TaskStatus) -> List[Task]:
        return [task for task in self.tasks.values() if task.status == status]

    def get_tasks_by_priority(self, priority: Priority) -> List[Task]:
        return [task for task in self.tasks.values() if task.priority == priority]

    def get_tasks_by_tag(self, tag: str) -> List[Task]:
        tag = tag.strip().lower()
        return [task for task in self.tasks.values() if tag in task.tags]

    def get_overdue_tasks(self) -> List[Task]:
        return [task for task in self.tasks.values() if task.is_overdue()]

    def search_tasks(self, query: str) -> List[Task]:
        query = query.lower().strip()
        if not query:
            return []
        
        results = []
        for task in self.tasks.values():
            if query in task.title.lower() or query in task.description.lower():
                results.append(task)
        return results

    def get_task_statistics(self) -> Dict:
        total = len(self.tasks)
        if total == 0:
            return {
                'total': 0,
                'todo': 0,
                'in_progress': 0,
                'done': 0,
                'overdue': 0,
                'completion_rate': 0.0
            }
        
        stats = {
            'total': total,
            'todo': len(self.get_tasks_by_status(TaskStatus.TODO)),
            'in_progress': len(self.get_tasks_by_status(TaskStatus.IN_PROGRESS)),
            'done': len(self.get_tasks_by_status(TaskStatus.DONE)),
            'overdue': len(self.get_overdue_tasks()),
        }
        stats['completion_rate'] = (stats['done'] / total) * 100
        return stats

    def archive_completed_tasks(self) -> int:
        archived_count = 0
        for task in list(self.tasks.values()):
            if task.status == TaskStatus.DONE:
                task.status = TaskStatus.ARCHIVED
                archived_count += 1
        
        if archived_count > 0:
            self.save_tasks()
        
        return archived_count

    def get_high_priority_incomplete_tasks(self) -> List[Task]:
        return [
            task for task in self.tasks.values()
            if task.priority in [Priority.HIGH, Priority.CRITICAL]
            and task.status in [TaskStatus.TODO, TaskStatus.IN_PROGRESS]
        ]

    def bulk_update_priority(self, task_ids: List[int], priority: Priority) -> int:
        updated_count = 0
        for task_id in task_ids:
            task = self.get_task(task_id)
            if task:
                task.priority = priority
                task.updated_at = datetime.now()
                updated_count += 1
        
        if updated_count > 0:
            self.save_tasks()
        
        return updated_count

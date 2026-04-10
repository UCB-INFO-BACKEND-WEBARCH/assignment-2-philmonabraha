from datetime import datetime, timedelta, timezone

from flask import Blueprint, current_app, jsonify, request
from marshmallow import ValidationError

from ..extensions import db
from ..jobs import send_due_soon_notification
from ..models import Task
from ..queue import get_queue
from ..schemas import TaskCreateSchema, TaskOutputSchema, TaskUpdateSchema

tasks_bp = Blueprint("tasks", __name__)

task_create_schema = TaskCreateSchema()
task_update_schema = TaskUpdateSchema()
task_output_schema = TaskOutputSchema()
tasks_output_schema = TaskOutputSchema(many=True)


def should_queue_notification(due_date):
    if due_date is None:
        return False

    now = datetime.now(timezone.utc)
    if due_date.tzinfo is None:
        due_date = due_date.replace(tzinfo=timezone.utc)

    return now < due_date <= now + timedelta(hours=24)


@tasks_bp.get("/tasks")
def get_tasks():
    query = Task.query

    completed = request.args.get("completed")
    if completed is not None:
        if completed.lower() not in {"true", "false"}:
            return jsonify({"error": "completed must be true or false"}), 400
        query = query.filter(Task.completed.is_(completed.lower() == "true"))

    tasks = query.order_by(Task.created_at.desc()).all()
    return jsonify({"tasks": tasks_output_schema.dump(tasks)}), 200


@tasks_bp.get("/tasks/<int:task_id>")
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify({"error": "Task not found"}), 404
    return jsonify({"task": task_output_schema.dump(task)}), 200


@tasks_bp.post("/tasks")
def create_task():
    payload = request.get_json(silent=True) or {}

    try:
        data = task_create_schema.load(payload)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400

    task = Task(**data)
    db.session.add(task)
    db.session.commit()

    notification_queued = False
    if should_queue_notification(task.due_date):
        queue = get_queue(current_app.config["REDIS_URL"])
        queue.enqueue(send_due_soon_notification, task.title)
        notification_queued = True

    return (
        jsonify(
            {
                "task": task_output_schema.dump(task),
                "notification_queued": notification_queued,
            }
        ),
        201,
    )


@tasks_bp.put("/tasks/<int:task_id>")
def update_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify({"error": "Task not found"}), 404

    payload = request.get_json(silent=True) or {}

    try:
        data = task_update_schema.load(payload, partial=True)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400

    for key, value in data.items():
        setattr(task, key, value)

    db.session.commit()
    return jsonify({"task": task_output_schema.dump(task)}), 200


@tasks_bp.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify({"error": "Task not found"}), 404

    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted"}), 200


from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from pathlib import Path
from datetime import date

app = Flask(__name__)

# Database path
DATABASE_DIR = Path(__file__).parent / "database"
DATABASE_DIR.mkdir(exist_ok=True)

DB_PATH = DATABASE_DIR / "tasks.db"


# Database connection
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Create tasks table
def init_db():

    with get_db_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'Pending',
                priority TEXT DEFAULT 'Medium'
            )
        """)

        # Check whether priority column already exists
        columns = conn.execute(
            "PRAGMA table_info(tasks)"
        ).fetchall()

        column_names = [column["name"] for column in columns]

        # Add priority column to existing database
        if "priority" not in column_names:
            conn.execute("""
                ALTER TABLE tasks
                ADD COLUMN priority TEXT DEFAULT 'Medium'
            """)

        # Check whether due_date column already exists
        if "due_date" not in column_names:
            conn.execute("""
                 ALTER TABLE tasks
                 ADD COLUMN due_date TEXT
            """)

@app.route("/")
def home():

    # Get search and filter values from URL
    search_query = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "all").strip().lower()
    priority_filter = request.args.get("priority", "all").strip().lower()

    # Allow only valid status filters
    if status_filter not in ["all", "pending", "completed"]:
        status_filter = "all"

    # Allow only valid priority filters
    if priority_filter not in ["all", "low", "medium", "high"]:
        priority_filter = "all"

    # Get due date filter
    due_filter = request.args.get("due", "all").strip().lower()

    # Validate due date filter
    if due_filter not in ["all", "overdue", "today", "upcoming", "none"]:
        due_filter = "all"

    # Build dynamic SQL query
    query = "SELECT * FROM tasks WHERE 1=1"
    params = []

    # Search by task title
    if search_query:
        query += " AND title LIKE ?"
        params.append(f"%{search_query}%")

    # Filter by status
    if status_filter == "pending":
        query += " AND status = ?"
        params.append("Pending")

    elif status_filter == "completed":
        query += " AND status = ?"
        params.append("Completed")


    # Filter by priority
    if priority_filter != "all":
        query += " AND priority = ?"
        params.append(priority_filter.capitalize())

    # Filter by due date
    today = date.today().isoformat()

    if due_filter == "overdue":
        query += " AND due_date < ? AND status = ?"
        params.extend([today, "Pending"])

    elif due_filter == "today":
        query += " AND due_date = ?"
        params.append(today)

    elif due_filter == "upcoming":
        query += " AND due_date > ?"
        params.append(today)

    elif due_filter == "none":
        query += " AND (due_date IS NULL OR due_date = '')"

    # Sort tasks by latest first
    query += " ORDER BY id DESC"

    conn = get_db_connection()

    # Fetch filtered tasks
    tasks = conn.execute(
        query,
        params
    ).fetchall()

    # Check whether tasks are overdue
    today = date.today().isoformat()

    tasks = [dict(task) for task in tasks]

    for task in tasks:
        task["is_overdue"] = (
            task["due_date"] is not None
            and task["due_date"] < today
            and task["status"] == "Pending"
        )

    # Fetch all tasks for dashboard statistics
    all_tasks = conn.execute(
        "SELECT status FROM tasks"
    ).fetchall()

    conn.close()

    # Calculate statistics using all tasks
    total = len(all_tasks)

    completed = sum(
        1 for task in all_tasks
        if task["status"] == "Completed"
    )

    pending = total - completed

    stats = {
        "total": total,
        "pending": pending,
        "completed": completed
    }

    return render_template(
        "index.html",
        tasks=tasks,
        stats=stats,
        search_query=search_query,
        status_filter=status_filter,
        priority_filter=priority_filter,
        due_filter=due_filter
    )



@app.route("/add-task", methods=["POST"])
def add_task():

    task_title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "Medium").strip()
    due_date = request.form.get("due_date", "").strip()

    # Validate task title
    if not task_title:
        return "Task title cannot be empty!", 400

    # Validate priority
    if priority not in ["Low", "Medium", "High"]:
        priority = "Medium"

    conn = get_db_connection()

    conn.execute(
        """
        INSERT INTO tasks (title, description, priority, due_date)
        VALUES (?, ?, ?, ?)
        """,
        (task_title, description or None, priority, due_date or None)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))



# Display edit task page
@app.route("/edit-task/<int:task_id>", methods=["GET"])
def edit_task(task_id):

    conn = get_db_connection()

    task = conn.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    conn.close()

    if task is None:
        return "Task not found!", 404

    return render_template("edit_task.html", task=task)



# Update task
@app.route("/update-task/<int:task_id>", methods=["POST"])
def update_task(task_id):

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    due_date = request.form.get("due_date", "").strip()
    priority = request.form.get("priority", "Medium").strip()

    # Validate title
    if not title:
        return "Task title cannot be empty!", 400

    # Validate priority
    if priority not in ["Low", "Medium", "High"]:
        priority = "Medium"

    conn = get_db_connection()

    cursor = conn.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, priority = ?, due_date = ?
        WHERE id = ?
        """,
        (title, description, priority, due_date or None, task_id)
    )

    conn.commit()

    updated = cursor.rowcount

    conn.close()

    if updated == 0:
        return "Task not found!", 404

    return redirect(url_for("home"))


# Delete Task
@app.route("/delete-task/<int:task_id>", methods=["POST"])
def delete_task(task_id):

    conn = get_db_connection()

    cursor = conn.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    conn.commit()

    deleted = cursor.rowcount

    conn.close()

    if deleted == 0:
        return "Task not found!", 404

    return redirect(url_for("home"))


# Toggle Task Status
@app.route("/toggle-status/<int:task_id>", methods=["POST"])
def toggle_status(task_id):

    conn = get_db_connection()

    # Fetch current task status
    task = conn.execute(
        "SELECT status FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    # Check if task exists
    if task is None:
        conn.close()
        return "Task not found!", 404

    # Toggle status
    if task["status"] == "Pending":
        new_status = "Completed"
    else:
        new_status = "Pending"

    # Update database
    conn.execute(
        "UPDATE tasks SET status = ? WHERE id = ?",
        (new_status, task_id)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))



init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

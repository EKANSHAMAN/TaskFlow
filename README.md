# TaskFlow – Task Management Application

A simple and professional full-stack Task Management Application built using **Python, Flask, SQLite, HTML, and CSS**. TaskFlow helps users organize their daily activities, manage priorities, set deadlines, and track task progress through an intuitive dashboard.

## Features

- **Task Management (CRUD):** Create, view, edit, and delete tasks.
- **Task Status Management:** Mark tasks as Pending or Completed.
- **Priority Management:** Assign Low, Medium, or High priority to tasks.
- **Due Date Management:** Set and update deadlines for tasks.
- **Overdue Detection:** Automatically identify pending tasks with expired deadlines.
- **Search Tasks:** Search tasks by title.
- **Advanced Filtering:** Filter tasks by status, priority, and due date.
- **Task Description:** Add detailed descriptions to tasks.
- **Dashboard Statistics:** View total, pending, and completed task counts.
- **Data Persistence:** Store task information using SQLite.
- **Responsive UI:** Clean and user-friendly dashboard interface.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| SQLite | Database |
| HTML5 | Frontend structure |
| CSS3 | Styling and responsive UI |
| Jinja2 | Dynamic HTML rendering |

## Project Structure

```text
Python_Task_Manager_Project/
│
├── app.py
├── requirements.txt
├── database/
│   └── tasks.db
│
├── templates/
│   ├── index.html
│   └── edit_task.html
│
├── static/
│   └── css/
│       └── style.css
│
└── README.md
```

## Installation and Setup

Follow these steps to run TaskFlow locally.

### 1. Clone the Repository

```bash
git clone https://github.com/EKANSHAMAN/TaskFlow.git
```

### 2. Navigate to the Project Directory

```bash
cd TaskFlow
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

**macOS / Linux:**

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Browser

Visit:

```text
http://127.0.0.1:5000/
```

The application will automatically initialize the SQLite database and create the required table if it does not already exist.

## Database Schema

The application uses an SQLite database with a `tasks` table.

| Column | Description |
|---|---|
| id | Unique task identifier |
| title | Task title |
| description | Task description |
| status | Pending or Completed |
| priority | Low, Medium, or High |
| due_date | Task deadline |

## Application Logic

- Tasks are stored persistently in SQLite.
- Flask handles application routes and backend operations.
- Parameterized SQL queries are used for database operations.
- Jinja2 dynamically renders task information.
- Server-side validation checks task inputs.
- Overdue tasks are identified by comparing their deadlines with the current date.

## Future Improvements

- User authentication and authorization.
- User-specific task management.
- Task reminders and notifications.
- Dashboard analytics and visual reports.
- REST API integration.

## Author

**Ekansh Narayan Mishra**

GitHub: [Your GitHub Profile](https://github.com/EKANSHAMAN)

---

If you find this project useful, feel free to explore the code and contribute.

**Built with Python and Flask.**
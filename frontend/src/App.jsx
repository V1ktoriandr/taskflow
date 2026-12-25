import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Check,
  Plus,
  Trash2,
  ListTodo,
  CircleCheck,
  Circle,
  LoaderCircle,
} from "lucide-react";

const API = "/api";

export default function App() {
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [filter, setFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const loadTasks = useCallback(async () => {
    try {
      const response = await fetch(`${API}/tasks`);

      if (!response.ok) {
        throw new Error("Unable to load tasks.");
      }

      const data = await response.json();
      setTasks(data.tasks);
      setError("");
    } catch {
      setError("Could not connect to TaskFlow API. Please try again.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadTasks();
  }, [loadTasks]);

  const addTask = async (event) => {
    event.preventDefault();

    if (!title.trim() || saving) return;

    setSaving(true);
    setError("");

    try {
      const response = await fetch(`${API}/tasks`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: title.trim(),
          description: description.trim(),
        }),
      });

      if (!response.ok) {
        throw new Error("Task creation failed.");
      }

      const newTask = await response.json();
      setTasks((current) => [...current, newTask]);
      setTitle("");
      setDescription("");
    } catch {
      setError("Unable to create task. Please try again.");
    } finally {
      setSaving(false);
    }
  };

  const toggleTask = async (task) => {
    if (task.completed) return;

    try {
      const response = await fetch(
        `${API}/tasks/${task.id}/complete`,
        { method: "PATCH" }
      );

      if (!response.ok) {
        throw new Error("Task update failed.");
      }

      const updatedTask = await response.json();

      setTasks((current) =>
        current.map((item) =>
          item.id === task.id ? updatedTask : item
        )
      );
    } catch {
      setError("Unable to update task.");
    }
  };

  const deleteTask = async (id) => {
    try {
      const response = await fetch(`${API}/tasks/${id}`, {
        method: "DELETE",
      });

      if (!response.ok) {
        throw new Error("Task deletion failed.");
      }

      setTasks((current) => current.filter((task) => task.id !== id));
    } catch {
      setError("Unable to delete task.");
    }
  };

  const filteredTasks = useMemo(() => {
    if (filter === "active") {
      return tasks.filter((task) => !task.completed);
    }

    if (filter === "completed") {
      return tasks.filter((task) => task.completed);
    }

    return tasks;
  }, [tasks, filter]);

  const completedCount = tasks.filter((task) => task.completed).length;
  const activeCount = tasks.length - completedCount;
  const progress = tasks.length
    ? Math.round((completedCount / tasks.length) * 100)
    : 0;

  return (
    <main className="page">
      <header className="topbar">
        <a className="brand" href="/">
          <span className="brand-icon"><Check size={19} /></span>
          <span>taskflow</span>
        </a>
        <span className="topbar-label">PERSONAL WORKSPACE</span>
      </header>

      <section className="dashboard">
        <div className="welcome">
          <div className="eyebrow">YOUR PERSONAL SPACE</div>
          <h1>My tasks<span>.</span></h1>
          <p>Small steps every day lead to big things.</p>
        </div>

        <div className="stats">
          <div className="stat-card">
            <span className="stat-icon"><ListTodo size={19} /></span>
            <span className="stat-label">Total tasks</span>
            <strong>{tasks.length}</strong>
          </div>

          <div className="stat-card">
            <span className="stat-icon"><Circle size={19} /></span>
            <span className="stat-label">In progress</span>
            <strong>{activeCount}</strong>
          </div>

          <div className="stat-card">
            <span className="stat-icon completed-icon">
              <CircleCheck size={19} />
            </span>
            <span className="stat-label">Completed</span>
            <strong>{completedCount}</strong>
          </div>
        </div>

        <section className="progress-card">
          <div className="progress-heading">
            <div>
              <span className="section-label">YOUR PROGRESS</span>
              <h2>You're making progress!</h2>
            </div>
            <strong>{progress}%</strong>
          </div>

          <div className="progress-track">
            <div
              className="progress-fill"
              style={{ width: `${progress}%` }}
            />
          </div>

          <p>{completedCount} of {tasks.length} tasks completed</p>
        </section>

        <section className="task-section">
          <div className="section-heading">
            <div>
              <span className="section-label">YOUR LIST</span>
              <h2>Tasks</h2>
            </div>

            <div className="filters">
              {["all", "active", "completed"].map((item) => (
                <button
                  key={item}
                  className={filter === item ? "filter active-filter" : "filter"}
                  onClick={() => setFilter(item)}
                >
                  {item.charAt(0).toUpperCase() + item.slice(1)}
                </button>
              ))}
            </div>
          </div>

          <form className="add-form" onSubmit={addTask}>
            <div className="add-inputs">
              <input
                value={title}
                onChange={(event) => setTitle(event.target.value)}
                placeholder="What needs to be done?"
                aria-label="Task title"
                maxLength={200}
                required
              />
              <input
                value={description}
                onChange={(event) => setDescription(event.target.value)}
                placeholder="Add a description (optional)"
                aria-label="Task description"
              />
            </div>

            <button className="add-button" disabled={saving || !title.trim()}>
              {saving ? <LoaderCircle className="spin" size={18} /> : <Plus size={19} />}
              Add task
            </button>
          </form>

          {error && <div className="error-message">{error}</div>}

          <div className="task-list">
            {loading ? (
              <div className="empty-state">
                <LoaderCircle className="spin" size={25} />
                <p>Loading your tasks...</p>
              </div>
            ) : filteredTasks.length === 0 ? (
              <div className="empty-state">
                <ListTodo size={30} />
                <h3>No tasks here yet</h3>
                <p>Add a task above and get started.</p>
              </div>
            ) : (
              filteredTasks.map((task) => (
                <article className="task-item" key={task.id}>
                  <button
                    className={task.completed ? "task-check checked" : "task-check"}
                    onClick={() => toggleTask(task)}
                    disabled={task.completed}
                    aria-label="Complete task"
                  >
                    {task.completed && <Check size={15} />}
                  </button>

                  <div className="task-content">
                    <h3 className={task.completed ? "task-title done" : "task-title"}>
                      {task.title}
                    </h3>
                    {task.description && (
                      <p>{task.description}</p>
                    )}
                    <span className={task.completed ? "task-status done-status" : "task-status"}>
                      {task.completed ? "Completed" : "In progress"}
                    </span>
                  </div>

                  <button
                    className="delete-button"
                    onClick={() => deleteTask(task.id)}
                    aria-label="Delete task"
                    title="Delete task"
                  >
                    <Trash2 size={17} />
                  </button>
                </article>
              ))
            )}
          </div>
        </section>

        <footer>
          <span>taskflow</span>
          <span>One task at a time.</span>
        </footer>
      </section>
    </main>
  );
}

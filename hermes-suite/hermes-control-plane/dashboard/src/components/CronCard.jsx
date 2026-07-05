import React, { useEffect, useState } from "react";

export default function CronCard() {
  const [cronJobs, setCronJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [newJob, setNewJob] = useState({ id: "", schedule: "", task: "" });
  const [submitting, setSubmitting] = useState(false);

  // Load existing cron jobs
  useEffect(() => {
    fetch("http://localhost:8000/cron")
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data) => {
        setCronJobs(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setError(err.message);
        setLoading(false);
      });
  }, []);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setNewJob((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!newJob.id || !newJob.schedule || !newJob.task) {
      alert("Все поля обязательны");
      return;
    }
    setSubmitting(true);
    fetch("http://localhost:8000/cron", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(newJob),
    })
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((created) => {
        setCronJobs((prev) => [...prev, created]);
        setNewJob({ id: "", schedule: "", task: "" });
      })
      .catch((err) => {
        console.error(err);
        alert(`Ошибка при создании задачи: ${err.message}`);
      })
      .finally(() => setSubmitting(false));
  };

  if (loading)
    return (
      <div className="card">
        <h2 className="title">Cron‑операции</h2>
        <p>Загрузка…</p>
      </div>
    );
  if (error)
    return (
      <div className="card">
        <h2 className="title">Cron‑операции</h2>
        <p>Ошибка: {error}</p>
      </div>
    );

  return (
    <div className="card">
      <h2 className="title">Cron‑операции</h2>
      <ul style={{ marginTop: "0.5rem", paddingLeft: "1.2rem" }}>
        {cronJobs.map((job) => (
          <li key={job.id}>
            <strong>{job.id}</strong> – {job.schedule} – {job.task} –
            {job.enabled ? " включено" : " отключено"}
          </li>
        ))}
      </ul>

      <hr style={{ margin: "1rem 0", borderColor: "rgba(255,255,255,0.1)" }} />

      <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
        <input
          type="text"
          name="id"
          placeholder="ID задачи"
          value={newJob.id}
          onChange={handleChange}
          required
          style={{ padding: "0.4rem", borderRadius: "4px", border: "1px solid rgba(255,255,255,0.2)" }}
        />
        <input
          type="text"
          name="schedule"
          placeholder="Расписание (cron)"
          value={newJob.schedule}
          onChange={handleChange}
          required
          style={{ padding: "0.4rem", borderRadius: "4px", border: "1px solid rgba(255,255,255,0.2)" }}
        />
        <input
          type="text"
          name="task"
          placeholder="Задача (описание)"
          value={newJob.task}
          onChange={handleChange}
          required
          style={{ padding: "0.4rem", borderRadius: "4px", border: "1px solid rgba(255,255,255,0.2)" }}
        />
        <button
          type="submit"
          disabled={submitting}
          style={{
            padding: "0.5rem",
            borderRadius: "6px",
            border: "none",
            background: "hsl(210, 70%, 55%)",
            color: "white",
            cursor: "pointer",
            transition: "background 0.2s",
          }}
        >
          {submitting ? "Создание…" : "Создать задачу"}
        </button>
      </form>
    </div>
  );
}

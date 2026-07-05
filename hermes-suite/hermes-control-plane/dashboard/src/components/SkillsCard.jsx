import React, { useEffect, useState } from "react";

export default function SkillsCard() {
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("http://localhost:8000/skills")
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data) => {
        setSkills(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) return <div className="card"><h2 className="title">Навыки</h2><p>Загрузка…</p></div>;
  if (error) return <div className="card"><h2 className="title">Навыки</h2><p>Ошибка: {error}</p></div>;

  return (
    <div className="card">
      <h2 className="title">Навыки</h2>
      <ul style={{ marginTop: "0.5rem", paddingLeft: "1.2rem" }}>
        {skills.map((s) => (
          <li key={s.id}>{s.name} (v{s.version}) – {s.description}</li>
        ))}
      </ul>
    </div>
  );
}

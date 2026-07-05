import React, { useEffect, useState } from "react";

export default function ProfilesCard() {
  const [profiles, setProfiles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("http://localhost:8000/profiles")
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data) => {
        setProfiles(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) return <div className="card"><h2 className="title">Профили</h2><p>Загрузка…</p></div>;
  if (error) return <div className="card"><h2 className="title">Профили</h2><p>Ошибка: {error}</p></div>;

  return (
    <div className="card">
      <h2 className="title">Профили</h2>
      <ul style={{ marginTop: "0.5rem", paddingLeft: "1.2rem" }}>
        {profiles.map((p) => (
          <li key={p.name}>{p.name} – {p.description}</li>
        ))}
      </ul>
    </div>
  );
}

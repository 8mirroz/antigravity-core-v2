import React from "react";
import ProfilesCard from "./components/ProfilesCard.jsx";
import SkillsCard from "./components/SkillsCard.jsx";
import CronCard from "./components/CronCard.jsx";

export default function App() {
  return (
    <div style={{ padding: "2rem" }}>
      <h1 className="title" style={{ textAlign: "center" }}>Hermes Control Plane</h1>
      <p className="subtitle" style={{ textAlign: "center", marginBottom: "2rem" }}>
        Управление агентами, навыками, расписаниями и журналами
      </p>
      <div className="grid">
        <ProfilesCard />
        <SkillsCard />
        <CronCard />
      </div>
    </div>
  );
}

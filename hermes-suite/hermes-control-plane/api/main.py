from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
import asyncio
from datetime import datetime

app = FastAPI(title="Hermes Control Plane API", version="0.1.0")

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Profile(BaseModel):
    name: str
    description: str = ""
    tool_permissions: List[str] = []

class Skill(BaseModel):
    id: str
    name: str
    version: str = "1.0.0"
    description: str = ""

class CronJob(BaseModel):
    id: str
    schedule: str
    task: str
    enabled: bool = True

# In‑memory store with sample data
profiles: Dict[str, Profile] = {
    "Researcher": Profile(name="Researcher", description="Can browse web and read docs", tool_permissions=["web_search", "file_read"])
}
skills: Dict[str, Skill] = {
    "web-search": Skill(id="web-search", name="Web Search", description="Searches the internet"),
    "code-interpreter": Skill(id="code-interpreter", name="Code Interpreter", description="Executes Python code")
}
cron_jobs: Dict[str, CronJob] = {
    "daily-cleanup": CronJob(id="daily-cleanup", schedule="0 0 * * *", task="cleanup_logs")
}

@app.get("/profiles", response_model=List[Profile])
def list_profiles():
    return list(profiles.values())

@app.post("/profiles", response_model=Profile)
def create_profile(profile: Profile):
    if profile.name in profiles:
        raise HTTPException(status_code=400, detail="Profile already exists")
    profiles[profile.name] = profile
    return profile

@app.get("/skills", response_model=List[Skill])
def list_skills():
    return list(skills.values())

@app.post("/skills", response_model=Skill)
def create_skill(skill: Skill):
    if skill.id in skills:
        raise HTTPException(status_code=400, detail="Skill already exists")
    skills[skill.id] = skill
    return skill

@app.get("/cron", response_model=List[CronJob])
def list_cron_jobs():
    return list(cron_jobs.values())

@app.post("/cron", response_model=CronJob)
def create_cron_job(job: CronJob):
    if job.id in cron_jobs:
        raise HTTPException(status_code=400, detail="Cron job already exists")
    cron_jobs[job.id] = job
    return job

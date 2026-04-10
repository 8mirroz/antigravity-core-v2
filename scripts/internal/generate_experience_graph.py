import json
import os
from pathlib import Path

def generate_obsidian_report(mastery_path, output_path):
    if not os.path.exists(mastery_path):
        print("Mastery DB not found.")
        return
        
    with open(mastery_path, "r") as f:
        mastery = json.load(f)
        
    md = "# 🧠 Agent Experience & Mastery Graph\n\n"
    md += "Этот отчет генерируется автоматически на основе логов выполнения задач. Он отражает реальное «мастерство» Агента в использовании различных навыков.\n\n"
    
    md += "| Skill | Status | Success Rate | Top Tasks | Mastery Score |\n"
    md += "|-------|--------|--------------|-----------|---------------|\n"
    
    for skill, data in mastery.items():
        success = data.get("success", 0)
        failed = data.get("failed", 0)
        total = success + failed
        rate = (success / total) if total > 0 else 0
        
        # Determine status emoji
        status = "🟢 High" if rate > 0.8 and total > 5 else "🟡 Neutral"
        if rate < 0.5 and total > 3: status = "🔴 Failing"
        if total == 0: status = "⚪ New"
        
        # Get top tasks
        affinity = data.get("task_affinity", {})
        top_tasks = sorted(affinity.items(), key=lambda x: x[1], reverse=True)[:2]
        top_tasks_str = ", ".join([f"{k} (x{v:.1f})" for k, v in top_tasks]) or "N/A"
        
        # Calculate mastery score (heuristic)
        score = rate * (1 + (total / 10))
        
        md += f"| **{skill}** | {status} | {rate:.1%} ({success}/{total}) | {top_tasks_str} | {score:.2f} |\n"
        
    md += "\n---\n*Last Updated: " + os.popen("date").read().strip() + "*\n"
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Obsidian report generated: {output_path}")

def main():
    mastery_path = "repos/packages/agent-os/scripts/mastery.json"
    # Try to find Obsidian projects folder or default to /tmp/ for now
    output_path = "docs/ki/AGENT_EXPERIENCE_GRAPH.md"
    os.makedirs("docs/ki", exist_ok=True)
    generate_obsidian_report(mastery_path, output_path)

if __name__ == "__main__":
    main()

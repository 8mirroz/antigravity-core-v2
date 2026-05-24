#!/usr/bin/env python3
"""
Cleanup duplicate cron jobs for Zera's agent ecosystem.
Focus: Remove philosophy love/war/time duplicates, keep 1-2 max.
"""

import subprocess
import json
import re

def run_cmd(cmd):
    """Run shell command and return output."""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout

def parse_jobs_output(output):
    """Parse hermes cron list output into job dicts."""
    jobs = []
    current_job = {}
    
    for line in output.split('\n'):
        # Match job_id
        job_id_match = re.match(r'job_id:\s*([a-f0-9]+)', line.strip())
        if job_id_match:
            if current_job:
                jobs.append(current_job)
            current_job = {'job_id': job_id_match.group(1)}
            continue
        
        # Match name
        name_match = re.match(r'name:\s*(.+)', line.strip())
        if name_match:
            current_job['name'] = name_match.group(1).strip()
            continue
        
        # Match state
        state_match = re.match(r'state:\s*(.+)', line.strip())
        if state_match:
            current_job['state'] = state_match.group(1).strip()
            continue
        
        # Match schedule
        schedule_match = re.match(r'schedule:\s*(.+)', line.strip())
        if schedule_match:
            current_job['schedule'] = schedule_match.group(1).strip()
            continue
    
    if current_job:
        jobs.append(current_job)
    
    return jobs

def categorize_jobs(jobs):
    """Categorize jobs by type."""
    philosophy = []
    zero_idle = []
    research = []
    self_evo = []
    other = []
    
    for job in jobs:
        name = job.get('name', '').lower()
        
        if any(x in name for x in ['philosoph', 'love', 'war', 'time']):
            philosophy.append(job)
        elif 'zero-idle' in name:
            zero_idle.append(job)
        elif any(x in name for x in ['research', 'repo scout', 'source analyst', 'competitor']):
            research.append(job)
        elif any(x in name for x in ['self-evolution', 'evolution', 'karpathy']):
            self_evo.append(job)
        else:
            other.append(job)
    
    return {
        'philosophy': philosophy,
        'zero_idle': zero_idle,
        'research': research,
        'self_evo': self_evo,
        'other': other
    }

def main():
    print("🔍 Analyzing cron jobs...")
    
    # Get job list
    output = run_cmd("cd /Users/user/antigravity-core && hermes cron list 2>&1")
    
    # Save raw output for debugging
    with open('/tmp/cron_jobs_raw.txt', 'w') as f:
        f.write(output)
    
    jobs = parse_jobs_output(output)
    print(f"Total jobs parsed: {len(jobs)}")
    
    # Categorize
    cats = categorize_jobs(jobs)
    
    print(f"\n📊 Categorization:")
    print(f"  Philosophy (love/war/time): {len(cats['philosophy'])}")
    print(f"  Zero-Idle: {len(cats['zero_idle'])}")
    print(f"  Research: {len(cats['research'])}")
    print(f"  Self-evolution: {len(cats['self_evo'])}")
    print(f"  Other: {len(cats['other'])}")
    
    # Identify philosophy duplicates to remove (keep 1-2 max)
    philosophy_to_remove = cats['philosophy'][2:]  # Keep first 2
    
    print(f"\n🗑️  Philosophy jobs to remove ({len(philosophy_to_remove)}):")
    for job in philosophy_to_remove[:15]:
        print(f"  - {job.get('job_id')}: {job.get('name', 'N/A')}")
    if len(philosophy_to_remove) > 15:
        print(f"  ... and {len(philosophy_to_remove) - 15} more")
    
    # Save removal list
    with open('/tmp/jobs_to_remove.json', 'w') as f:
        json.dump([j.get('job_id') for j in philosophy_to_remove], f, indent=2)
    
    print(f"\n✅ Analysis complete. Removal list saved to /tmp/jobs_to_remove.json")
    print("To execute removal, run the cleanup script with --execute flag")

if __name__ == '__main__':
    main()

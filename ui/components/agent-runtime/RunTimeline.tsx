import React from 'react';
import { AgentRunEvent } from '../primitives/types';

interface RunTimelineProps {
  runId: string;
  agentId: string;
  events: AgentRunEvent[];
}

export const RunTimeline: React.FC<RunTimelineProps> = ({ runId, agentId, events }) => {
  return (
    <div className="flex flex-col gap-4 p-4 rounded-lg bg-surface border border-border text-textPrimary font-sans">
      <div className="flex justify-between items-center pb-2 border-b border-border">
        <div>
          <span className="text-xs font-mono text-textSecondary">RUN ID: {runId}</span>
          <h3 className="text-sm font-semibold text-primary">Agent: {agentId}</h3>
        </div>
        <span className="px-2 py-0.5 text-xs rounded bg-primary/10 text-primary font-mono">
          LIVE STREAM
        </span>
      </div>

      <div className="relative pl-6 flex flex-col gap-3 before:absolute before:left-2 before:top-2 before:bottom-2 before:w-0.5 before:bg-border">
        {events.map((evt, idx) => (
          <div key={idx} className="relative flex flex-col gap-1">
            <div className={`absolute -left-6 top-1 w-2.5 h-2.5 rounded-full border-2 border-background ${
              evt.type === 'run.started' ? 'bg-primary' :
              evt.type === 'approval.required' ? 'bg-warning' :
              evt.type === 'run.failed' ? 'bg-danger' :
              evt.type === 'run.completed' ? 'bg-success' : 'bg-textSecondary'
            }`} />
            
            <div className="flex items-center justify-between text-xs font-mono">
              <span className="font-bold uppercase tracking-wider">{evt.type}</span>
              <span className="text-textSecondary">{evt.timestamp}</span>
            </div>

            {evt.tool && (
              <div className="text-xs font-mono bg-background/50 p-2 rounded border border-border/50">
                <span className="text-primary font-bold">Tool: </span>
                <span>{evt.tool}</span>
                {evt.argumentsPreview && (
                  <pre className="mt-1 text-[10px] opacity-80 overflow-x-auto">
                    {JSON.stringify(evt.argumentsPreview, null, 2)}
                  </pre>
                )}
              </div>
            )}

            {evt.summary && (
              <p className="text-xs text-textSecondary mt-0.5">{evt.summary}</p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

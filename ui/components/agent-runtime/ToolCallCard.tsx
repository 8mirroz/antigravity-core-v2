import React from 'react';

interface ToolCallCardProps {
  toolName: string;
  argumentsPreview: Record<string, unknown>;
  status: 'PENDING' | 'EXECUTING' | 'SUCCESS' | 'ERROR';
  resultPreview?: string;
  errorMessage?: string;
}

export const ToolCallCard: React.FC<ToolCallCardProps> = ({
  toolName,
  argumentsPreview,
  status,
  resultPreview,
  errorMessage,
}) => {
  return (
    <div className="rounded-md border border-border bg-surface p-3 font-mono text-xs flex flex-col gap-2">
      <div className="flex items-center justify-between">
        <span className="font-semibold text-primary">🛠️ {toolName}</span>
        <span
          className={`px-1.5 py-0.5 text-[10px] font-bold rounded ${
            status === 'SUCCESS' ? 'bg-success/20 text-success' :
            status === 'ERROR' ? 'bg-danger/20 text-danger' :
            status === 'EXECUTING' ? 'bg-warning/20 text-warning animate-pulse' :
            'bg-border text-textSecondary'
          }`}
        >
          {status}
        </span>
      </div>

      <div className="bg-background/80 p-2 rounded text-[11px] text-textSecondary overflow-x-auto">
        <div className="text-[10px] text-textSecondary/60 font-bold uppercase mb-1">Arguments</div>
        <pre>{JSON.stringify(argumentsPreview, null, 2)}</pre>
      </div>

      {resultPreview && (
        <div className="bg-background/50 p-2 rounded border border-success/30 text-[11px] text-success">
          <div className="text-[10px] uppercase font-bold text-success/70 mb-1">Result</div>
          <pre className="whitespace-pre-wrap">{resultPreview}</pre>
        </div>
      )}

      {errorMessage && (
        <div className="bg-danger/10 p-2 rounded border border-danger/40 text-[11px] text-danger">
          <div className="text-[10px] uppercase font-bold text-danger/80 mb-1">Error</div>
          <p>{errorMessage}</p>
        </div>
      )}
    </div>
  );
};

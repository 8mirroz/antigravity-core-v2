import React from 'react';

interface ApprovalCardProps {
  approvalId: string;
  actionTitle: string;
  riskLevel: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  description: string;
  targetFiles?: string[];
  onApprove: (id: string) => void;
  onReject: (id: string) => void;
}

export const ApprovalCard: React.FC<ApprovalCardProps> = ({
  approvalId,
  actionTitle,
  riskLevel,
  description,
  targetFiles,
  onApprove,
  onReject,
}) => {
  const riskColor =
    riskLevel === 'CRITICAL' || riskLevel === 'HIGH'
      ? 'border-danger bg-danger/5 text-danger'
      : 'border-warning bg-warning/5 text-warning';

  return (
    <div className={`rounded-lg border-2 p-4 flex flex-col gap-3 font-sans ${riskColor}`}>
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-base">⚠️</span>
          <h4 className="font-bold text-sm text-textPrimary">{actionTitle}</h4>
        </div>
        <span className="px-2 py-0.5 text-xs font-mono font-bold rounded uppercase bg-background border border-current">
          RISK: {riskLevel}
        </span>
      </div>

      <p className="text-xs text-textSecondary">{description}</p>

      {targetFiles && targetFiles.length > 0 && (
        <div className="text-xs font-mono bg-background/80 p-2 rounded border border-border">
          <div className="text-[10px] text-textSecondary uppercase font-bold mb-1">Target Paths</div>
          <ul className="list-disc pl-4 space-y-0.5">
            {targetFiles.map((file, idx) => (
              <li key={idx} className="text-textPrimary">{file}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="flex justify-end gap-2 pt-2 border-t border-border/40">
        <button
          onClick={() => onReject(approvalId)}
          className="px-3 py-1.5 text-xs font-bold rounded bg-surface hover:bg-surfaceHover text-textPrimary border border-border transition-colors"
        >
          Reject & Stop
        </button>
        <button
          onClick={() => onApprove(approvalId)}
          className="px-4 py-1.5 text-xs font-bold rounded bg-primary hover:bg-primary/90 text-white transition-colors"
        >
          Approve & Proceed
        </button>
      </div>
    </div>
  );
};

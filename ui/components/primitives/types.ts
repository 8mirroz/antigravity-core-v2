/**
 * Agent OS UI Component Event & Contract Types
 */

export type AgentRunEventType =
  | 'run.started'
  | 'tool.requested'
  | 'approval.required'
  | 'artifact.created'
  | 'run.failed'
  | 'run.completed';

export interface AgentRunEvent {
  type: AgentRunEventType;
  runId: string;
  agentId: string;
  timestamp: string;
  tool?: string;
  argumentsPreview?: Record<string, unknown>;
  approvalId?: string;
  riskLevel?: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  artifactId?: string;
  artifactKind?: string;
  errorMessage?: string;
  summary?: string;
}

export interface ComponentProvenance {
  sourceRegistry: 'cult-ui' | 'watermelon-ui' | 'skiper-ui' | 'ali-imam' | 'internal';
  originalUrl: string;
  commitHash: string;
  importedAt: string;
}

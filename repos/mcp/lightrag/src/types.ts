// Core domain types for LightRAG system

export interface Document {
  id: string;
  content: string;
  metadata: Record<string, unknown>;
  createdAt: number;
  updatedAt: number;
}

export interface Chunk {
  id: string;
  documentId: string;
  content: string;
  index: number;
  tokenCount: number;
  metadata: Record<string, unknown>;
}

export interface Embedding {
  chunkId: string;
  vector: number[];
  model: string;
  dimensions: number;
}

export interface RetrievalResult {
  chunk: Chunk;
  score: number;
  rank: number;
}

export interface QueryContext {
  query: string;
  topK: number;
  filters?: Record<string, unknown>;
  debug: boolean;
}

export interface QueryResponse {
  answer: string;
  results: RetrievalResult[];
  latency: LatencyMetrics;
  debugInfo?: DebugInfo;
}

export interface LatencyMetrics {
  embeddingMs: number;
  retrievalMs: number;
  generationMs: number;
  totalMs: number;
}

export interface DebugInfo {
  retrievedChunks: Chunk[];
  scores: number[];
  promptPreview?: string;
  cacheHit?: boolean;
}

export interface IngestResult {
  documentId: string;
  chunksCreated: number;
  embeddingsGenerated: number;
  latency: number;
}

export interface EmbeddingCacheEntry {
  vector: number[];
  model: string;
  timestamp: number;
}

export interface EmbeddingCache {
  get(key: string): EmbeddingCacheEntry | undefined;
  set(key: string, entry: EmbeddingCacheEntry): void;
  has(key: string): boolean;
  size(): number;
  clear(): void;
  persist(): void;
  load(): void;
}

export type PdfMode = 'auto' | 'hybrid' | 'fast' | 'external-hybrid';
export type PdfQualityState = 'success' | 'degraded' | 'blocked';

export interface PdfStatus {
  installed: boolean;
  version: string;
  hybrid_backend_available: boolean;
  jdk: {
    available: boolean;
    version: string;
  };
  inbox_dir?: string;
  workspace_dir?: string;
}

export interface PdfManifest {
  hash: string;
  parser_version: string;
  requested_mode: PdfMode;
  effective_mode: PdfMode;
  timestamp: string;
  quality_state: PdfQualityState;
  degradation_reason?: string | null;
  page_count: number;
  file_size_bytes: number;
  source_path: string;
  pii_sanitized: boolean;
  injection_scrubbed: boolean;
  artifact_dir: string;
  artifacts: {
    markdown: string;
    json: string;
    manifest: string;
  };
}

export interface PdfExtractResult {
  status: 'success' | 'approval_required' | 'error';
  file_hash?: string;
  quality_state?: PdfQualityState;
  degradation_reason?: string | null;
  effective_mode?: PdfMode;
  manifest?: PdfManifest;
  markdown_path?: string;
  json_path?: string;
  markdown_content?: string;
  message?: string;
  error?: string;
}

export interface PdfIngestResult {
  extraction: PdfExtractResult;
  ingest?: IngestResult;
}


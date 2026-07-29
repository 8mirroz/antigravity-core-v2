// PDF Adapter — OpenDataLoader PDF 2.5.0 bridge for LightRAG

import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import path from 'node:path';
import fileSystem from 'node:fs';
import { PdfStatus, PdfExtractResult, PdfMode } from './types.js';

const execFileAsync = promisify(execFile);

export interface PdfExtractOptions {
  mode?: PdfMode;
  sanitizePii?: boolean;
}

export class PdfAdapter {
  private pythonScriptPath: string;
  private pythonExec: string;

  constructor(customPythonScriptPath?: string) {
    if (customPythonScriptPath) {
      this.pythonScriptPath = customPythonScriptPath;
    } else {
      // Resolve path to python/pdf_extractor.py relative to lightrag module
      const currentDir = path.dirname(new URL(import.meta.url).pathname);
      this.pythonScriptPath = path.resolve(currentDir, '../python/pdf_extractor.py');
    }
    this.pythonExec = process.env.PYTHON_EXEC || 'python3';
  }

  /**
   * Get PDF extractor and JDK health status.
   */
  async getStatus(): Promise<PdfStatus> {
    try {
      const { stdout } = await execFileAsync(this.pythonExec, [this.pythonScriptPath, 'status'], {
        env: { ...process.env },
        timeout: 10000,
      });
      return JSON.parse(stdout.trim()) as PdfStatus;
    } catch (err: any) {
      return {
        installed: false,
        version: '2.5.0',
        hybrid_backend_available: false,
        jdk: {
          available: false,
          version: 'none',
        },
      };
    }
  }

  /**
   * Extract PDF content to Markdown + JSON with bounding boxes & manifest.
   */
  async extractPdf(pdfPath: string, options: PdfExtractOptions = {}): Promise<PdfExtractResult> {
    const mode = options.mode || 'auto';
    const args = [
      this.pythonScriptPath,
      'extract',
      '--pdf',
      pdfPath,
      '--mode',
      mode,
    ];

    if (options.sanitizePii) {
      args.push('--sanitize-pii');
    }

    try {
      const { stdout, stderr } = await execFileAsync(this.pythonExec, args, {
        env: { ...process.env },
        timeout: mode === 'hybrid' || mode === 'auto' ? 600000 : 60000,
      });

      const parsed = JSON.parse(stdout.trim());
      return parsed as PdfExtractResult;
    } catch (err: any) {
      if (err.stdout) {
        try {
          return JSON.parse(err.stdout.trim()) as PdfExtractResult;
        } catch {
          // ignore
        }
      }

      return {
        status: 'error',
        error: err.stderr ? err.stderr.trim() : err.message || String(err),
      };
    }
  }
}

export const defaultPdfAdapter = new PdfAdapter();

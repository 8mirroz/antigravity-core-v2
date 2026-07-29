// Unit tests for pdfAdapter in LightRAG

import { describe, it, expect } from '@jest/globals';
import path from 'node:path';
import fs from 'node:fs';
import os from 'node:os';
import { PdfAdapter } from '../pdfAdapter.js';

describe('PdfAdapter', () => {
  const adapter = new PdfAdapter();

  it('should retrieve PDF status with JDK and OpenDataLoader version', async () => {
    const status = await adapter.getStatus();
    expect(status).toHaveProperty('version');
    expect(status).toHaveProperty('jdk');
    expect(status.jdk).toHaveProperty('available');
  });

  it('should reject pdf_extract for non-existent file', async () => {
    const res = await adapter.extractPdf('/nonexistent/path/doc.pdf');
    expect(res.status).toBe('error');
    expect(res.error).toBeDefined();
  });

  it('should extract PDF file located in workspace', async () => {
    const tmpPdf = path.join(process.cwd(), 'tmp_test_doc.pdf');
    fs.writeFileSync(tmpPdf, '%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF');

    try {
      const res = await adapter.extractPdf(tmpPdf, { mode: 'fast' });
      expect(res.status).toBe('success');
      expect(res.file_hash).toBeDefined();
      expect(res.markdown_path).toBeDefined();
      expect(res.json_path).toBeDefined();
      expect(res.manifest).toBeDefined();
      expect(res.manifest?.parser_version).toBe('2.5.0');
    } finally {
      if (fs.existsSync(tmpPdf)) {
        fs.unlinkSync(tmpPdf);
      }
    }
  });

  it('should handle approval_required for external-hybrid mode', async () => {
    const tmpPdf = path.join(process.cwd(), 'tmp_test_ext.pdf');
    fs.writeFileSync(tmpPdf, '%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF');

    try {
      delete process.env.APPROVAL_ENGINE_CONFIRMED;
      const res = await adapter.extractPdf(tmpPdf, { mode: 'external-hybrid' });
      expect(res.status).toBe('approval_required');
      expect(res.quality_state).toBe('blocked');
    } finally {
      if (fs.existsSync(tmpPdf)) {
        fs.unlinkSync(tmpPdf);
      }
    }
  });
});

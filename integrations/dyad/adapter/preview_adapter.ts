import { exec, execSync } from 'child_process';
import * as path from 'path';
import * as fs from 'fs';

export class PreviewAdapter {
  /**
   * Captures screenshots of the target application for visual testing.
   * Runs the dev server, executes Playwright capture, and stores images in artifacts.
   */
  public async captureScreenshots(
    projectPath: string,
    viewports: { width: number; height: number; name: string }[],
    routes: string[],
    outputDir: string
  ): Promise<string[]> {
    console.log(`[PreviewAdapter] Starting screenshots capture for: ${projectPath}`);

    // Ensure output directory exists
    if (!fs.existsSync(outputDir)) {
      fs.mkdirSync(outputDir, { recursive: true });
    }

    const capturedPaths: string[] = [];

    // Playwright script that runs locally
    const playwrightScript = `
import { chromium } from 'playwright';
import * as fs from 'fs';

(async () => {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext();

  const viewports = ${JSON.stringify(viewports)};
  const routes = ${JSON.stringify(routes)};
  const outputDir = ${JSON.stringify(outputDir)};

  for (const viewport of viewports) {
    const page = await context.newPage();
    await page.setViewportSize({ width: viewport.width, height: viewport.height });

    for (const route of routes) {
      const url = \`http://localhost:3000\${route}\`;
      console.log(\`[Playwright] Navigating to \${url} (\${viewport.name})\`);
      try {
        await page.goto(url, { waitUntil: 'networkidle', timeout: 5000 });
        const safeRouteName = route.replace(/[^a-zA-Z0-9]/g, '_') || 'index';
        const imgName = \`screenshot_\${viewport.name}_\${safeRouteName}.png\`;
        const imgPath = \`\${outputDir}/\${imgName}\`;
        await page.screenshot({ path: imgPath });
        console.log(\`[Playwright] Captured: \${imgPath}\`);
      } catch (err: any) {
        console.error(\`[Playwright] Failed to capture \${url}: \${err.message}\`);
      }
    }
    await page.close();
  }

  await browser.close();
})();
`;

    const scriptPath = path.join(projectPath, 'temp_capture.js');
    fs.writeFileSync(scriptPath, playwrightScript, 'utf8');

    // Run preview server in background
    console.log('[PreviewAdapter] Launching Vite preview server in background...');
    const serverProcess = exec('npm run dev', { cwd: projectPath });

    // Wait for server to start
    await new Promise((resolve) => setTimeout(resolve, 3000));

    try {
      // Run playwright script
      console.log('[PreviewAdapter] Running capture script...');
      execSync(`node ${scriptPath}`, { cwd: projectPath, stdio: 'inherit' });

      // Gather captured files
      const files = fs.readdirSync(outputDir);
      files.forEach((file) => {
        if (file.endsWith('.png')) {
          capturedPaths.push(path.join(outputDir, file));
        }
      });
    } catch (err: any) {
      console.error(`[PreviewAdapter] Capture execution failed: ${err.message}`);
    } finally {
      // Clean up script
      if (fs.existsSync(scriptPath)) {
        fs.unlinkSync(scriptPath);
      }
      // Kill server
      console.log('[PreviewAdapter] Stopping Vite preview server...');
      serverProcess.kill('SIGINT');
    }

    return capturedPaths;
  }
}

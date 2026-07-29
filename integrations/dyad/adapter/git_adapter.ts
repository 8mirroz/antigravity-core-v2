import { execSync } from 'child_process';
import * as path from 'path';
import * as fs from 'fs';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));


export class GitWorktreeManager {
  private repoPath: string;

  constructor(repoPath: string = path.resolve(__dirname, '../../../')) {
    this.repoPath = repoPath;
  }

  /**
   * Creates an isolated worktree for the given branch.
   */
  public createWorktree(branchName: string): string {
    const sanitizedBranch = branchName.replace(/[^a-zA-Z0-9/_-]/g, '');
    const folderName = sanitizedBranch.replace(/\//g, '-');
    const worktreePath = path.join(this.repoPath, '.worktrees', folderName);

    console.log(`[GitWorktreeManager] Creating isolated worktree at: ${worktreePath}`);

    // Ensure .worktrees folder exists
    const worktreesDir = path.join(this.repoPath, '.worktrees');
    if (!fs.existsSync(worktreesDir)) {
      fs.mkdirSync(worktreesDir, { recursive: true });
    }

    if (fs.existsSync(worktreePath)) {
      console.warn(`[GitWorktreeManager] Path already exists: ${worktreePath}. Attempting to clean/reuse.`);
      try {
        execSync(`git worktree remove -f ${worktreePath}`, { cwd: this.repoPath });
      } catch (e) {
        // Ignored
      }
      try {
        fs.rmSync(worktreePath, { recursive: true, force: true });
      } catch (e) {
        // Ignored
      }
    }

    try {
      // Create worktree and branch
      execSync(`git worktree add -b ${sanitizedBranch} ${worktreePath} HEAD`, {
        cwd: this.repoPath,
        stdio: 'inherit'
      });
      console.log(`[GitWorktreeManager] Successfully created worktree for branch ${sanitizedBranch}`);
      return worktreePath;
    } catch (err: any) {
      console.error(`[GitWorktreeManager] Failed to create worktree: ${err.message}`);
      throw err;
    }
  }

  /**
   * Lists all currently registered git worktrees.
   */
  public listWorktrees(): string[] {
    try {
      const output = execSync('git worktree list', { cwd: this.repoPath, encoding: 'utf8' });
      return output.trim().split('\n');
    } catch (err: any) {
      console.error(`[GitWorktreeManager] Failed to list worktrees: ${err.message}`);
      return [];
    }
  }

  /**
   * Safely removes a worktree and checks in the code.
   */
  public removeWorktree(worktreePath: string, force = false): void {
    console.log(`[GitWorktreeManager] Removing worktree at: ${worktreePath}`);
    try {
      const forceFlag = force ? '-f' : '';
      execSync(`git worktree remove ${forceFlag} ${worktreePath}`, {
        cwd: this.repoPath,
        stdio: 'inherit'
      });
      console.log(`[GitWorktreeManager] Successfully removed worktree.`);
    } catch (err: any) {
      console.error(`[GitWorktreeManager] Failed to remove worktree: ${err.message}`);
      throw err;
    }
  }
}

// CLI Support
const isRunningAsCli = process.argv[1] && (
  process.argv[1].endsWith('git_adapter.ts') || 
  process.argv[1].endsWith('git_adapter.js')
);

if (isRunningAsCli) {
  const args = process.argv.slice(2);
  const action = args[0]; // create, list, remove

  const manager = new GitWorktreeManager();

  if (action === 'create') {
    const branch = args[1];
    if (!branch) {
      console.error('Usage: node --experimental-strip-types git_adapter.ts create <branch-name>');
      process.exit(1);
    }
    manager.createWorktree(branch);
  } else if (action === 'list') {
    console.log(manager.listWorktrees().join('\n'));
  } else if (action === 'remove') {
    const wtPath = args[1];
    if (!wtPath) {
      console.error('Usage: node --experimental-strip-types git_adapter.ts remove <path>');
      process.exit(1);
    }
    manager.removeWorktree(wtPath);
  } else {
    console.error('Unknown action. Use "create", "list", or "remove".');
    process.exit(1);
  }
}


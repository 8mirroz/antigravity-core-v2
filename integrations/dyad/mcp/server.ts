import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import * as fs from 'fs';
import * as path from 'path';
import { execSync } from 'child_process';

const server = new Server(
  {
    name: 'agent-os-app-studio',
    version: '1.0.0',
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// Read permissions policy
const permissionsPath = path.resolve(__dirname, './policies/permissions.yaml');

// In memory task representation
let currentTask = {
  id: 'TASK-102',
  title: 'Создать dashboard состояния parent/child runtime',
  description: 'Потребуется список child runs, состояние worktree, текущий stage, ошибки валидации.',
  status: 'IN_PROGRESS'
};

// Register MCP tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: 'project.get_spec',
        description: 'Read the compiled APP_SPEC.yaml for the current project.',
        inputSchema: { type: 'object', properties: {} }
      },
      {
        name: 'project.get_design_tokens',
        description: 'Read the design tokens config (tokens.json) and DESIGN.md instructions.',
        inputSchema: { type: 'object', properties: {} }
      },
      {
        name: 'api.get_openapi_schema',
        description: 'Read the OpenAPI REST schemas to bind forms and tables.',
        inputSchema: {
          type: 'object',
          properties: {
            schemaPath: { type: 'string', description: 'Path to OpenAPI spec file' }
          }
        }
      },
      {
        name: 'tasks.get_current_task',
        description: 'Get details about the current task assigned to Dyad App Studio.',
        inputSchema: { type: 'object', properties: {} }
      },
      {
        name: 'tests.run_safe',
        description: 'Safely run validation commands (lint, typecheck, tests) inside worktree.',
        inputSchema: {
          type: 'object',
          properties: {
            commands: { type: 'array', items: { type: 'string' } }
          }
        }
      },
      {
        name: 'review.submit_candidate',
        description: 'Submit the generated code candidate for QA, visual regression, and Codex hardening.',
        inputSchema: {
          type: 'object',
          properties: {
            commitMessage: { type: 'string', description: 'Message explaining code additions' }
          },
          required: ['commitMessage']
        }
      }
    ]
  };
});

// Handle MCP tools execution
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case 'project.get_spec': {
        const specPath = path.resolve(process.cwd(), './APP_SPEC.yaml');
        if (fs.existsSync(specPath)) {
          const content = fs.readFileSync(specPath, 'utf8');
          return { content: [{ type: 'text', text: content }] };
        }
        return {
          content: [{ type: 'text', text: 'Error: APP_SPEC.yaml not found at root.' }],
          isError: true
        };
      }

      case 'project.get_design_tokens': {
        const designPath = path.resolve(process.cwd(), './DESIGN.md');
        let content = '';
        if (fs.existsSync(designPath)) {
          content += `### DESIGN.md:\n${fs.readFileSync(designPath, 'utf8')}\n\n`;
        }
        const tokensPath = path.resolve(process.cwd(), './design/tokens.json');
        if (fs.existsSync(tokensPath)) {
          content += `### tokens.json:\n${fs.readFileSync(tokensPath, 'utf8')}`;
        }
        return { content: [{ type: 'text', text: content || 'Design system instructions not found.' }] };
      }

      case 'api.get_openapi_schema': {
        const schemaPath = (args?.schemaPath as string) || './docs/openapi.json';
        const absolutePath = path.resolve(process.cwd(), schemaPath);
        if (fs.existsSync(absolutePath)) {
          const content = fs.readFileSync(absolutePath, 'utf8');
          return { content: [{ type: 'text', text: content }] };
        }
        return {
          content: [{ type: 'text', text: `Error: OpenAPI schema not found at ${schemaPath}` }],
          isError: true
        };
      }

      case 'tasks.get_current_task': {
        return { content: [{ type: 'text', text: JSON.stringify(currentTask, null, 2) }] };
      }

      case 'tests.run_safe': {
        const commands = (args?.commands as string[]) || ['npm run lint', 'npm run build'];
        const results: string[] = [];
        let hasFailed = false;

        for (const cmd of commands) {
          // Prevent shell injections or destructive commands
          if (cmd.includes('rm ') || cmd.includes('&&') || cmd.includes('||') || cmd.includes(';')) {
            results.push(`Command "${cmd}" was blocked by Security Policy.`);
            hasFailed = true;
            continue;
          }
          try {
            results.push(`Executing: ${cmd}`);
            const output = execSync(cmd, { encoding: 'utf8', stdio: 'pipe' });
            results.push(`Output:\n${output}`);
          } catch (err: any) {
            results.push(`Failed:\n${err.stdout || ''}\n${err.message}`);
            hasFailed = true;
            break;
          }
        }
        return { content: [{ type: 'text', text: results.join('\n\n') }], isError: hasFailed };
      }

      case 'review.submit_candidate': {
        const commitMsg = (args?.commitMessage as string) || 'dyad: auto-generated code check-in';
        // Run pre-checks
        try {
          execSync('git add .', { stdio: 'pipe' });
          execSync(`git commit -m "${commitMsg}"`, { stdio: 'pipe' });
          return {
            content: [{ type: 'text', text: 'Candidate successfully submitted. Running Automated Review...' }]
          };
        } catch (err: any) {
          return {
            content: [{ type: 'text', text: `Failed to commit candidate: ${err.message}` }],
            isError: true
          };
        }
      }

      default:
        throw new Error(`Tool not found: ${name}`);
    }
  } catch (error: any) {
    return {
      content: [{ type: 'text', text: `Error: ${error.message}` }],
      isError: true,
    };
  }
});

// Run server using stdio transport
async function run() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('[Agent-OS App Studio] MCP Server running on stdio');
}

run().catch((error) => {
  console.error('Fatal error running server:', error);
  process.exit(1);
});

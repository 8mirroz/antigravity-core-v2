#!/usr/bin/env node
const { spawn } = require('child_process');

// The generic normalizer expects the target command to be passed as arguments.
// Usage: node mcp_schema_normalizer.js <command> [args...]
const args = process.argv.slice(2);

if (args.length === 0) {
    console.error('Usage: mcp_schema_normalizer.js <command> [args...]');
    process.exit(1);
}

const targetCommand = args[0];
const targetArgs = args.slice(1);

const child = spawn(targetCommand, targetArgs, {
    stdio: ['pipe', 'pipe', 'inherit'],
    env: process.env,
    shell: true // Ensure command is resolved properly across platforms
});

// Forward stdin to the child process
process.stdin.pipe(child.stdin);

let buffer = '';

child.stdout.on('data', (chunk) => {
    buffer += chunk.toString();
    const lines = buffer.split('\n');
    // Keep the last partial line in the buffer
    buffer = lines.pop() || '';
    
    for (const line of lines) {
        if (!line.trim()) {
            console.log(line);
            continue;
        }
        try {
            const msg = JSON.parse(line);
            
            // Normalize tools/list response
            if (msg.result && Array.isArray(msg.result.tools)) {
                for (const tool of msg.result.tools) {
                    if (!tool.inputSchema) {
                        tool.inputSchema = { type: 'object', properties: {} };
                    } else if (typeof tool.inputSchema === 'object') {
                        if (!tool.inputSchema.type) {
                            tool.inputSchema.type = 'object';
                        }
                        if (!tool.inputSchema.properties) {
                            tool.inputSchema.properties = {};
                        }
                    }
                }
            }
            
            // Output the normalized JSON
            process.stdout.write(JSON.stringify(msg) + '\n');
        } catch (e) {
            // Not JSON or parse error, pass through unchanged
            process.stdout.write(line + '\n');
        }
    }
});

child.on('close', (code) => {
    process.exit(code || 0);
});

child.on('error', (err) => {
    console.error('Proxy error:', err);
    process.exit(1);
});

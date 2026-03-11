import * as fs from 'fs/promises';
import * as path from 'path';

const CORE_DIR = process.env.ANTIGRAVITY_CORE_DIR || path.join(process.env.HOME || '', 'antigravity-core');

const CONTEXT_MAPPING: Record<string, string[]> = {
    'routing': [
        'configs/orchestrator/router.yaml',
        'configs/orchestrator/models.yaml'
    ],
    'standards': [
        'configs/rules/ENGINEERING_STANDARDS.md'
    ],
    'security': [
        'configs/rules/SECURITY_RULES.md'
    ],
    'meta_prompt': [
        'configs/rules/META_PROMPT.md'
    ],
    'qwen': [
        'configs/rules/QWEN.md',
        'configs/tooling/qwen_context_agent.json'
    ]
};

export async function readContext(query: string): Promise<string> {
    const q = query.toLowerCase();
    let requestedTopics: string[] = [];

    for (const topic of Object.keys(CONTEXT_MAPPING)) {
        if (q.includes(topic)) {
            requestedTopics.push(topic);
        }
    }

    if (requestedTopics.length === 0) {
        return `Unknown context requested: '${query}'. Available topics: ${Object.keys(CONTEXT_MAPPING).join(', ')}`;
    }

    let fullContext = '';

    const expandEnvVars = (text: string): string => {
        return text.replace(/\$([A-Z0-9_]+)|\$\{([A-Z0-9_]+)\}/g, (match, p1, p2) => {
            const varName = p1 || p2;
            return process.env[varName] !== undefined ? process.env[varName] : match;
        });
    };

    for (const topic of requestedTopics) {
        fullContext += `\n\n--- CONTEXT: ${topic.toUpperCase()} ---\n`;
        for (const relPath of CONTEXT_MAPPING[topic]) {
            const fullPath = path.join(CORE_DIR, relPath);
            try {
                let content = await fs.readFile(fullPath, 'utf8');
                if (topic === 'routing') {
                    content = expandEnvVars(content);
                }
                fullContext += `\nFile: ${relPath}\n${content}\n`;
            } catch (err: unknown) {
                fullContext += `\nFile: ${relPath} (Error: could not read file. It may not exist yet.)\n`;
            }
        }
    }

    return fullContext;
}

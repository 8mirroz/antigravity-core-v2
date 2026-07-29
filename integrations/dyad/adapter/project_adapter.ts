import * as fs from 'fs';
import * as path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));


export interface AppSpec {
  schema_version: string;
  project: {
    id: string;
    type: string;
    repository: string;
    target_branch: string;
    owner: string;
  };
  product: {
    objective: string;
    users: string[];
  };
  design: {
    design_system: string;
    tokens: string;
    density: 'compact' | 'comfortable' | 'loose';
    responsive: boolean;
  };
  pages: {
    route: string;
    purpose: string;
  }[];
  backend: {
    mode: 'existing_api' | 'mock' | 'new_api' | 'none';
    openapi?: string;
    mock_server?: boolean;
    direct_database_access?: boolean;
  };
  constraints: {
    no_production_credentials: boolean;
    no_direct_main_commit: boolean;
    no_schema_migrations: boolean;
    no_unapproved_dependencies: boolean;
  };
  acceptance: {
    commands: string[];
    visual_tests: {
      required: boolean;
      viewports: string[];
    };
  };
}

export class AppSpecCompiler {
  private schemaPath: string;

  constructor() {
    this.schemaPath = path.resolve(__dirname, '../schemas/app-spec.schema.json');
  }

  /**
   * Compiles user prompt into structured APP_SPEC.yaml and DESIGN.md files.
   */
  public async compile(prompt: string, outputPath: string): Promise<AppSpec> {
    console.log(`[AppSpecCompiler] Compiling prompt: "${prompt}"...`);

    // In a real-world multi-agent system, this calls an LLM with the app-spec.schema.json
    // to map the prompt into the required JSON/YAML structure.
    // Here we generate a structured manifest based on prompt keywords to demonstrate the compiler behavior.
    const projectId = this.slugify(prompt) || 'dyad-generated-app';
    const spec: AppSpec = {
      schema_version: "1.0",
      project: {
        id: projectId,
        type: prompt.toLowerCase().includes('dashboard') ? 'internal_web_app' : 'crud_interface',
        repository: 'partsops-ai-manager',
        target_branch: `feature/${projectId}`,
        owner: 'agent-os'
      },
      product: {
        objective: prompt,
        users: ['admin', 'operator']
      },
      design: {
        design_system: './DESIGN.md',
        tokens: './design/tokens.json',
        density: 'comfortable',
        responsive: true
      },
      pages: this.extractPages(prompt),
      backend: {
        mode: prompt.toLowerCase().includes('api') ? 'existing_api' : 'mock',
        mock_server: true,
        direct_database_access: false
      },
      constraints: {
        no_production_credentials: true,
        no_direct_main_commit: true,
        no_schema_migrations: true,
        no_unapproved_dependencies: true
      },
      acceptance: {
        commands: ['pnpm lint', 'pnpm build'],
        visual_tests: {
          required: true,
          viewports: ['1440x900', '390x844']
        }
      }
    };

    // Validate against JSON schema if schema exists
    this.validateSpec(spec);

    // Write output as YAML-formatted string
    const yamlContent = this.toYaml(spec);
    fs.writeFileSync(outputPath, yamlContent, 'utf8');
    console.log(`[AppSpecCompiler] Successfully generated APP_SPEC.yaml at ${outputPath}`);

    // Also generate DESIGN.md if it doesn't exist
    const designPath = path.join(path.dirname(outputPath), 'DESIGN.md');
    if (!fs.existsSync(designPath)) {
      const designContent = this.generateDefaultDesignDoc();
      fs.writeFileSync(designPath, designContent, 'utf8');
      console.log(`[AppSpecCompiler] Successfully generated default DESIGN.md at ${designPath}`);
    }

    return spec;
  }

  private slugify(text: string): string {
    return text
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/(^-|-$)+/g, '');
  }

  private extractPages(prompt: string): { route: string; purpose: string }[] {
    const pages = [{ route: '/', purpose: 'Главная страница панели' }];
    if (prompt.toLowerCase().includes('settings') || prompt.toLowerCase().includes('настройк')) {
      pages.push({ route: '/settings', purpose: 'Настройки системы' });
    }
    if (prompt.toLowerCase().includes('user') || prompt.toLowerCase().includes('пользов')) {
      pages.push({ route: '/users', purpose: 'Управление пользователями' });
    }
    if (prompt.toLowerCase().includes('history') || prompt.toLowerCase().includes('истори')) {
      pages.push({ route: '/history', purpose: 'История логов и транзакций' });
    }
    return pages;
  }

  private validateSpec(spec: AppSpec): void {
    if (!fs.existsSync(this.schemaPath)) {
      console.warn(`[AppSpecCompiler] Schema file not found at ${this.schemaPath}. Skipping strict validation.`);
      return;
    }
    // Simple schema presence validation for critical fields
    if (!spec.project.id || !spec.product.objective || !spec.design.design_system) {
      throw new Error('[AppSpecCompiler] Validation failed: Missing critical fields in spec.');
    }
  }

  private toYaml(obj: any, indent = 0): string {
    const spaces = ' '.repeat(indent);
    let yaml = '';
    for (const key in obj) {
      if (Object.prototype.hasOwnProperty.call(obj, key)) {
        const val = obj[key];
        if (typeof val === 'object' && !Array.isArray(val) && val !== null) {
          yaml += `${spaces}${key}:\n${this.toYaml(val, indent + 2)}`;
        } else if (Array.isArray(val)) {
          yaml += `${spaces}${key}:\n`;
          val.forEach((item) => {
            if (typeof item === 'object') {
              yaml += `${spaces}  -\n${this.toYaml(item, indent + 4)}`;
            } else {
              yaml += `${spaces}  - "${item}"\n`;
            }
          });
        } else if (typeof val === 'string') {
          yaml += `${spaces}${key}: "${val.replace(/"/g, '\\"')}"\n`;
        } else {
          yaml += `${spaces}${key}: ${val}\n`;
        }
      }
    }
    return yaml;
  }

  private generateDefaultDesignDoc(): string {
    return `# Design Specification

## Layout Principles
- Dark Mode first layout.
- High visual density with compact headers and navigation items.
- Focus on clean tabular data presentation with sorting and filtering options.

## Fonts
- Primary Font: Inter, sans-serif
- Monospace Font: JetBrains Mono (for logs or console output)

## Color Palette
- Background: #020817
- Foreground: #f8fafc
- Card Background: #030d25
- Primary Accent: #7c3aed (Violet)
- Success State: #10b981 (Emerald)
- Warning State: #f59e0b (Amber)
- Danger State: #ef4444 (Red)
`;
  }
}

// CLI Support
const isRunningAsCli = process.argv[1] && (
  process.argv[1].endsWith('project_adapter.ts') || 
  process.argv[1].endsWith('project_adapter.js')
);

if (isRunningAsCli) {
  const args = process.argv.slice(2);
  const promptIndex = args.indexOf('--prompt');
  const outIndex = args.indexOf('--output');

  if (promptIndex === -1) {
    console.error('Usage: node --experimental-strip-types project_adapter.ts --prompt "..." [--output "./APP_SPEC.yaml"]');
    process.exit(1);
  }

  const prompt = args[promptIndex + 1];
  const output = outIndex !== -1 ? args[outIndex + 1] : './APP_SPEC.yaml';

  const compiler = new AppSpecCompiler();
  compiler.compile(prompt, output)
    .then(() => process.exit(0))
    .catch((err) => {
      console.error('Compilation failed:', err);
      process.exit(1);
    });
}


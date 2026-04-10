import type { Config } from 'drizzle-kit';

export default {
  // Schema location
  schema: './src/db/schema/index.ts',

  // Migrations output directory
  out: './drizzle',

  // Database dialect
  dialect: 'postgresql',

  // Database credentials
  dbCredentials: {
    url: process.env.DATABASE_URL!,
  },

  // Verbose logging in development
  verbose: process.env.NODE_ENV === 'development',

  // Strict mode for type safety
  strict: true,

  // Tables filter (optional)
  // tablesFilter: ['myapp_*'],
} satisfies Config;

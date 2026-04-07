#!/usr/bin/env node
import { Command } from "commander";
import chalk from "chalk";

const program = new Command();

program
  .name("my-cli")
  .description("CLI tool description")
  .version("0.1.0");

program
  .command("run")
  .description("Run the main task")
  .option("--dry-run", "Preview without executing", false)
  .action(({ dryRun }) => {
    if (dryRun) {
      console.log(chalk.yellow("[dry-run] Would execute task"));
      return;
    }
    console.log(chalk.green("✓ Task executed"));
  });

program.parse();

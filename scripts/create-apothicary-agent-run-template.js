#!/usr/bin/env node

const fs = require("fs");
const path = require("path");

function usage() {
  console.error("Usage: node scripts/create-apothicary-agent-run-template.js <task-id> [--force]");
}

const args = process.argv.slice(2);
const taskId = args.find((arg) => !arg.startsWith("--"));
const force = args.includes("--force");

if (!taskId) {
  usage();
  process.exit(1);
}

if (!/^[A-Za-z0-9._-]+$/.test(taskId)) {
  console.error("Task ID may contain only letters, numbers, dots, underscores, and hyphens.");
  process.exit(1);
}

const repoRoot = path.resolve(__dirname, "..");
const templateDir = path.join(repoRoot, "apothicary-harness", "task-workspace-template");
const runsDir = path.join(repoRoot, "apothicary-agent-runs");
const runDir = path.join(runsDir, taskId);

if (!fs.existsSync(templateDir)) {
  console.error(`Template directory not found: ${templateDir}`);
  process.exit(1);
}

if (fs.existsSync(runDir) && !force) {
  console.error(`Run folder already exists: ${runDir}`);
  console.error("Pass --force to replace it.");
  process.exit(1);
}

fs.mkdirSync(runsDir, { recursive: true });

if (fs.existsSync(runDir) && force) {
  fs.rmSync(runDir, { recursive: true, force: true });
}

fs.cpSync(templateDir, runDir, { recursive: true, errorOnExist: !force, force });

console.log("Created Apothicary agent run workspace:");
console.log(`- ${runDir}`);
console.log("Copied from template:");
console.log(`- ${templateDir}`);


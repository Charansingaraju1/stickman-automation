#!/usr/bin/env node

import process from 'node:process';
import { pathToFileURL } from 'node:url';

const BLOCK_RULES = [
  {
    id: 'unix-root-delete',
    pattern: /(?:^|[;&|]\s*)(?:sudo\s+)?rm\s+(?:-[A-Za-z]*r[A-Za-z]*f[A-Za-z]*|-[A-Za-z]*f[A-Za-z]*r[A-Za-z]*)\s+(?:--\s+)?\/(?:\*|\s|$)/i,
    message: 'recursive deletion of the filesystem root'
  },
  {
    id: 'filesystem-format',
    pattern: /(?:^|[;&|]\s*)(?:sudo\s+)?mkfs(?:\.[A-Za-z0-9_-]+)?\b/i,
    message: 'filesystem formatting command'
  },
  {
    id: 'raw-disk-overwrite',
    pattern: /\bdd\b[^\n]*\bof=\/dev\/(?:sd|nvme|vd|xvd)[A-Za-z0-9_-]*/i,
    message: 'raw disk overwrite'
  },
  {
    id: 'windows-drive-format',
    pattern: /(?:^|[;&|]\s*)format(?:\.com)?\s+[A-Za-z]:/i,
    message: 'Windows drive format'
  },
  {
    id: 'windows-root-delete',
    pattern: /remove-item\b[^\n]*-(?:recurse|r)\b[^\n]*-(?:force|fo)\b[^\n]*(?:[A-Za-z]:\\(?:\s|$)|[A-Za-z]:\\\*)/i,
    message: 'recursive deletion of a Windows drive root'
  },
  {
    id: 'git-force-push-main',
    pattern: /\bgit\s+push\b[^\n]*(?:--force(?:-with-lease)?|-f)\b[^\n]*\bmain\b/i,
    message: 'force-push targeting main branch (high-stakes checkpoint required)'
  },
  {
    id: 'remote-pipe-to-shell',
    pattern: /\b(?:curl|wget|irm|invoke-webrequest)\b[^\n]*\|\s*(?:sh|bash|zsh|pwsh|powershell|iex)\b/i,
    message: 'unverified remote script piped directly to shell execution'
  }
];

function readStdin() {
  return new Promise((resolve, reject) => {
    let input = '';
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', chunk => {
      input += chunk;
      if (input.length > 1024 * 1024) {
        reject(new Error('hook payload exceeds 1 MiB'));
      }
    });
    process.stdin.on('end', () => resolve(input));
    process.stdin.on('error', reject);
  });
}

function firstString(...values) {
  for (const value of values) {
    if (typeof value === 'string' && value.trim()) return value.trim();
  }
  return '';
}

export function extractCommand(payload) {
  const args = payload?.tool_args ?? payload?.toolArgs ?? payload?.arguments ?? {};
  return firstString(
    args.CommandLine,
    args.commandLine,
    args.command,
    args.cmd,
    payload?.command,
    payload?.cmd
  );
}

export function evaluateCommand(command) {
  for (const rule of BLOCK_RULES) {
    if (rule.pattern.test(command)) {
      return {allowed: false, rule: rule.id, reason: rule.message};
    }
  }
  return {allowed: true, rule: null, reason: 'no destructive command pattern matched'};
}

async function main() {
  let raw;
  try {
    raw = await readStdin();
  } catch (error) {
    console.error(`AG Kit hook warning: ${error.message}`);
    return 0;
  }

  let payload;
  try {
    payload = JSON.parse(raw || '{}');
  } catch {
    console.error('AG Kit hook warning: Antigravity sent invalid JSON; allowing the call to avoid a runtime-wide lockout.');
    return 0;
  }

  const command = extractCommand(payload);
  if (!command) {
    console.log('AG Kit hook: no command payload detected; allowed.');
    return 0;
  }

  const result = evaluateCommand(command);
  if (!result.allowed) {
    console.error(`BLOCKED by AG Kit (${result.rule}): ${result.reason}.`);
    return 1;
  }

  console.log('APPROVED by AG Kit: command passed the destructive-operation gate.');
  return 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  process.exitCode = await main();
}


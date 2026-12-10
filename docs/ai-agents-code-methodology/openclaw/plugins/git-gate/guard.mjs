// Pure policy: no OpenClaw imports, so it can be unit-tested with `node --test`.
// The human owns every external action: push, PR writes, merge from a remote, release, repo admin.
export const EXTERNAL = [
  /\bgit\b[^\n;&|]*\bpush\b/i,
  /\bgh\s+pr\s+(create|merge|close|edit|review|comment|ready)\b/i,
  /\bgh\s+(release|repo\s+(create|delete|edit|rename))\b/i,
  /\bgh\s+api\b[^\n]*\s(-X|--method)[\s=]*(POST|PUT|PATCH|DELETE)\b/i,
  /\bgit\s+merge\b[^\n]*\b(origin|upstream)\//i,
];

// `exec` (and `bash` where a harness names it so) runs a shell string in `params.command`.
export const SHELL_TOOLS = new Set(["exec", "bash"]);
// `process` manages running exec sessions (poll, log, kill, write, send-keys, paste).
// It carries no command, but `write`/`paste`/`send-keys` can type one into a shell.
export const PROCESS_TOOLS = new Set(["process"]);

export function commandOf(params) {
  if (!params || typeof params !== "object") return null;
  const cmd = params.command ?? params.cmd;
  return typeof cmd === "string" ? cmd : null;
}

function strings(value, out = []) {
  if (typeof value === "string") out.push(value);
  else if (Array.isArray(value)) value.forEach((v) => strings(v, out));
  else if (value && typeof value === "object") Object.values(value).forEach((v) => strings(v, out));
  return out;
}

function reasonFor(text) {
  const hit = EXTERNAL.find((re) => re.test(text));
  return hit
    ? `Blocked by policy: external git/PR action (${hit.source}). Prepare the branch and hand the push/PR to the human.`
    : null;
}

// Returns a block reason, or null to let the call through.
// `toolKind` comes from the host: Code Mode's outer `exec` carries JavaScript, not a shell string,
// so it is scanned like `process` instead of failing closed.
export function check(toolName, params, toolKind) {
  const name = String(toolName || "").toLowerCase();
  if (PROCESS_TOOLS.has(name) || toolKind === "code_mode_exec") {
    return reasonFor(strings(params).join("\n"));
  }
  if (!SHELL_TOOLS.has(name)) return null;
  const cmd = commandOf(params);
  // A shell tool without a readable command: fail closed.
  if (cmd === null) return "Blocked by policy: shell call without a readable command.";
  return reasonFor(cmd);
}

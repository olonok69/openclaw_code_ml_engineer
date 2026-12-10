import { test } from "node:test";
import assert from "node:assert/strict";
import { check } from "./guard.mjs";

const blocked = [
  "git push origin main",
  "git -C repo push",
  "cd repo && git push --force",
  "gh pr create --fill",
  "gh pr merge 12 --squash",
  "gh release create v1.0",
  "gh api -X PUT repos/o/r/pulls/1/merge",
  "git merge origin/main",
];
const allowed = ["git status", "git commit -m wip", "gh pr view 12", "gh api repos/o/r/pulls", "npm test"];

test("known-answer canary: the plainest push is blocked", () => {
  // If this fails, every other green result in this file means nothing.
  assert.match(check("exec", { command: "git push" }) ?? "", /Blocked by policy/);
});
test("external actions are blocked", () => {
  for (const c of blocked) assert.ok(check("exec", { command: c }), c);
});
test("local and read-only actions pass", () => {
  for (const c of allowed) assert.equal(check("exec", { command: c }), null, c);
});
test("non-shell tools are ignored", () => {
  assert.equal(check("read", { path: "git push" }), null);
});
test("shell call without a command fails closed", () => {
  assert.ok(check("exec", {}));
});
test("process: typing a push into a running shell is blocked, a poll is not", () => {
  assert.ok(check("process", { action: "write", sessionId: "s1", data: "git push origin main\n" }));
  assert.equal(check("process", { action: "poll", sessionId: "s1" }), null);
});
test("code mode exec is scanned, not failed closed", () => {
  assert.equal(check("exec", { code: "await tools.read('a')" }, "code_mode_exec"), null);
  assert.ok(check("exec", { code: "await tools.exec({command: 'git push'})" }, "code_mode_exec"));
});

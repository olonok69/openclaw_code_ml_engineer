import { definePluginEntry } from "openclaw/plugin-sdk/plugin-entry";
import { check } from "./guard.mjs";

export default definePluginEntry({
  id: "git-gate",
  name: "Git gate",
  description: "Blocks external git and PR actions in exec calls.",
  register(api) {
    api.on("before_tool_call", (event, ctx) => {
      try {
        const reason = check(event.toolName, event.params, event.toolKind ?? ctx?.toolKind);
        return reason ? { block: true, blockReason: reason } : undefined;
      } catch (err) {
        // A broken guard must not become an open door.
        return { block: true, blockReason: `Blocked by policy: git-gate error (${err})` };
      }
    });
  },
});

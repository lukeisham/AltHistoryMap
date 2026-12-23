import test from "node:test";
import assert from "node:assert/strict";
import { createMessages } from "../app/messages.js";

test("say writes the line and clear empties it", () => {
  const line = { textContent: "" };
  const messages = createMessages(line);
  messages.say("Saved.");
  assert.equal(line.textContent, "Saved.");
  messages.clear();
  assert.equal(line.textContent, "");
});

import test from "node:test";
import assert from "node:assert/strict";
import { bindToolPanel } from "../app/toolpanel.js";
import { TOOLS_BY_LAYER } from "../app/tools.js";
import { createAppState } from "../app/state.js";
import { FakeElement, fakeDocument } from "./fakedom.js";

function setup() {
  const doc = fakeDocument();
  const make = () => new FakeElement("el", doc);
  const parts = Object.fromEntries(
    ["toolsEl", "brushInput", "brushValue", "flagsSection", "nameTagRow", "nameTagInput", "capitalRow", "capitalInput"].map((name) => [name, make()]),
  );
  const state = createAppState({ mode: "edit", layer: "political", glyph: "crown" });
  bindToolPanel({ ...parts, state });
  const tools = () => parts.toolsEl.children.map((button) => button.dataset.tool);
  return { ...parts, state, tools };
}

test("the tools offered follow the layer, and the Flags list shows only with the Flag tool", () => {
  const { state, tools, flagsSection } = setup();
  for (const layer of Object.keys(TOOLS_BY_LAYER)) {
    state.set({ layer });
    assert.deepEqual(tools(), [...TOOLS_BY_LAYER[layer]]);
    assert.equal(flagsSection.hidden, !TOOLS_BY_LAYER[layer].includes("flag"));
  }
});

test("a tool button chooses its tool, and the rows and brush follow it", () => {
  const { state, toolsEl, capitalRow, brushInput, brushValue } = setup();
  const city = toolsEl.children.find((button) => button.dataset.tool === "city");
  city.click();
  assert.equal(state.get().tool, "city");
  assert.equal(city.getAttribute("aria-pressed"), "true");
  assert.equal(capitalRow.hidden, false);
  assert.equal(brushInput.disabled, true);
  brushInput.value = "7";
  brushInput.dispatch("input");
  assert.equal(state.get().brush, 7);
  assert.equal(brushValue.textContent, "7 px");
});

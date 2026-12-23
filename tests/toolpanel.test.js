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
    ["toolsEl", "brushInput", "brushValue", "card", "cardTitle", "cardHint", "cardClose", "cardOpen", "brushSection", "symbolsSection", "flagsSection", "nameTagRow", "nameTagInput", "capitalRow", "capitalInput"].map((name) => [name, make()]),
  );
  const state = createAppState({ mode: "edit", layer: "political", glyph: "crown" });
  bindToolPanel({ ...parts, state });
  const tools = () => parts.toolsEl.children.map((button) => button.dataset.tool);
  return { ...parts, state, tools };
}

test("the tools offered follow the layer, and each settings section shows only with its tool", () => {
  const { state, tools, brushSection, symbolsSection, flagsSection, cardTitle } = setup();
  for (const layer of Object.keys(TOOLS_BY_LAYER)) {
    state.set({ layer });
    assert.deepEqual(tools(), [...TOOLS_BY_LAYER[layer]]);
  }
  state.set({ layer: "political", tool: "flag" });
  assert.deepEqual([brushSection.hidden, symbolsSection.hidden, flagsSection.hidden], [true, true, false]);
  state.set({ tool: "symbol" });
  assert.deepEqual([brushSection.hidden, symbolsSection.hidden, flagsSection.hidden], [true, false, true]);
  state.set({ tool: "paint" });
  assert.deepEqual([brushSection.hidden, symbolsSection.hidden, flagsSection.hidden], [false, true, true]);
  assert.equal(cardTitle.textContent, "Paint");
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

test("the settings card closes, and choosing a tool opens it again", () => {
  const { card, cardClose, cardOpen, toolsEl } = setup();
  cardClose.click();
  assert.deepEqual([card.hidden, cardOpen.hidden], [true, false]);
  toolsEl.children[0].click();
  assert.deepEqual([card.hidden, cardOpen.hidden], [false, true]);
});

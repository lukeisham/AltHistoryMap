import test from "node:test";
import assert from "node:assert/strict";
import { bindSymbols } from "../app/symbols.js";
import { createAppState } from "../app/state.js";
import { GLYPHS } from "../app/glyphs.js";
import { ITEM_TYPE } from "../app/dragitem.js";
import { FakeElement, fakeDocument } from "./fakedom.js";

test("each glyph gets a button that chooses it with the Symbol tool and can be dragged", () => {
  const container = new FakeElement("div", fakeDocument());
  const state = createAppState({ mode: "edit", layer: "political", glyph: GLYPHS[0].id });
  bindSymbols({ container, glyphs: GLYPHS, state });
  assert.deepEqual(container.children.map((button) => button.dataset.glyph), GLYPHS.map((glyph) => glyph.id));
  const [first, second] = container.children;
  assert.equal(first.getAttribute("aria-pressed"), "true");
  second.click();
  assert.equal(state.get().tool, "symbol");
  assert.equal(second.getAttribute("aria-pressed"), "true");
  assert.equal(first.getAttribute("aria-pressed"), "false");
  const sent = {};
  second.dispatch("dragstart", { dataTransfer: { setData: (type, value) => (sent[type] = value) } });
  assert.deepEqual(JSON.parse(sent[ITEM_TYPE]), { kind: "symbol", glyph: GLYPHS[1].id });
});

import test from "node:test";
import assert from "node:assert/strict";
import { bindCrestStrip } from "../app/creststrip.js";
import { createAppState } from "../app/state.js";
import { createModel, LAND } from "../app/model.js";
import { defaultCrest } from "../app/crestcells.js";
import { ITEM_TYPE } from "../app/dragitem.js";
import { FakeElement, fakeDocument } from "./fakedom.js";

function setup() {
  const doc = fakeDocument();
  const make = () => new FakeElement("el", doc);
  const [container, newButton, editButton] = [make(), make(), make()];
  const model = createModel(new Uint8Array(16).fill(LAND), 4);
  const state = createAppState({ mode: "edit", layer: "political", glyph: "crown" });
  const calls = [];
  const crests = { create: () => calls.push("create"), edit: (index) => calls.push(index) };
  bindCrestStrip({ container, newButton, editButton, state, model, crests });
  return { container, newButton, editButton, model, state, calls };
}

test("the list gains a thumbnail for each new crest", () => {
  const { container, model, editButton } = setup();
  assert.equal(container.children.length, 0);
  assert.equal(editButton.disabled, true);
  model.addCrest(defaultCrest(1, 2));
  assert.equal(container.children.length, 1);
  assert.equal(container.children[0].getAttribute("aria-label"), "Crest 1");
});

test("a thumbnail picks its crest, opens the maker on a double-click and can be dragged", () => {
  const { container, newButton, editButton, model, state, calls } = setup();
  model.addCrest(defaultCrest(1, 2));
  const thumb = container.children[0];
  thumb.click();
  assert.equal(state.get().crest, 0);
  assert.equal(thumb.getAttribute("aria-pressed"), "true");
  assert.equal(editButton.disabled, false);
  editButton.click();
  thumb.dispatch("dblclick");
  newButton.click();
  assert.deepEqual(calls, [0, 0, "create"]);
  const sent = {};
  thumb.dispatch("dragstart", { dataTransfer: { setData: (type, value) => (sent[type] = value) } });
  assert.deepEqual(JSON.parse(sent[ITEM_TYPE]), { kind: "crest", crest: 0 });
});

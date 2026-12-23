import test from "node:test";
import assert from "node:assert/strict";
import { createDesigns } from "../app/designs.js";
import { MAX_DESIGNS } from "../app/model.js";

function setup({ designs = [], editing = true, drawn = "cells" } = {}) {
  const opened = [];
  const said = [];
  const patches = [];
  const updated = [];
  const api = createDesigns({
    designer: { open: async (options) => (opened.push(options), drawn) },
    model: { name: "Rome", designs },
    state: { get: () => ({ colour: 1, colour2: 2 }), set: (patch) => patches.push(patch) },
    editor: { editGate: () => editing, addDesign: () => 0, updateDesign: (...args) => (updated.push(args), true) },
    say: (text) => said.push(text),
  });
  return { api, opened, said, patches, updated };
}

test("a new design is added and chosen with the Flag tool", async () => {
  const { api, opened, patches } = setup();
  await api.create();
  assert.equal(opened[0].fileName, "Rome-flag.png");
  assert.deepEqual(patches, [{ design: 0, tool: "flag" }]);
});

test("editing a placed flag saves the changes to its design", async () => {
  const { api, opened, updated, said } = setup({ designs: ["old"] });
  await api.editFlag({ design: 0 });
  assert.equal(opened[0].cells, "old");
  assert.deepEqual(updated, [[0, "cells"]]);
  assert.deepEqual(said, []);
});

test("the designer stays shut outside Edit mode, on a full list and for a flag with no design", async () => {
  const locked = setup({ editing: false });
  await locked.api.create();
  await locked.api.edit(0);
  const full = setup({ designs: Array(MAX_DESIGNS).fill("x") });
  await full.api.create();
  const bare = setup();
  await bare.api.editFlag({ design: -1 });
  assert.equal(locked.opened.length + full.opened.length + bare.opened.length, 0);
  assert.match(full.said[0], /full/);
  assert.match(bare.said[0], /no design/);
});

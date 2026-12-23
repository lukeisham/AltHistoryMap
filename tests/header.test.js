import test from "node:test";
import assert from "node:assert/strict";
import { bindHeader } from "../app/header.js";
import { createAppState } from "../app/state.js";
import { FakeElement } from "./fakedom.js";

function setup() {
  const make = (value) => Object.assign(new FakeElement("el", {}), { value });
  const parts = {
    view: make("view"),
    edit: make("edit"),
    name: make(),
    mark: make(),
    note: make(),
  };
  const actionNames = ["open", "save", "save-as", "png", "sandbox"];
  for (const name of actionNames) parts[name] = make();
  const root = {
    querySelectorAll: (selector) => (selector.startsWith("input") ? [parts.view, parts.edit] : [parts.mark]),
    querySelector(selector) {
      const [, key, value] = selector.match(/\[data-(role|action)="([^"]+)"\]/);
      if (key === "action") return parts[value];
      return value === "map-name" ? parts.name : parts.note;
    },
  };
  const state = createAppState({ mode: "view", layer: "political", glyph: "crown" });
  const ran = [];
  let dirty = false;
  const model = { name: "Untitled map" };
  const actions = {
    isDirty: () => dirty,
    open: () => ran.push("open"),
    save: () => ran.push("save"),
    saveAs: () => ran.push("save-as"),
    exportPng: () => ran.push("png"),
  };
  globalThis.document = { title: "" };
  const header = bindHeader({ root, state, model, actions, openSandbox: () => ran.push("sandbox") });
  return { parts, state, model, header, ran, actionNames, setDirty: (value) => (dirty = value) };
}

test("the mode switch and the state follow each other, and each file button runs its own action", () => {
  const { parts, state, ran, actionNames } = setup();
  assert.equal(parts.view.checked, true);
  parts.edit.checked = true;
  parts.edit.dispatch("change");
  assert.equal(state.get().mode, "edit");
  state.set({ mode: "view" });
  assert.equal(parts.view.checked, true);
  assert.equal(parts.edit.checked, false);
  for (const name of actionNames) parts[name].click();
  assert.deepEqual(ran, actionNames);
});

test("refresh shows the name and the unsaved mark, and a narrow window disables Edit", () => {
  const { parts, model, header, setDirty } = setup();
  model.name = "Rome";
  setDirty(true);
  header.refresh();
  assert.equal(parts.name.textContent, "Rome");
  assert.equal(parts.mark.hidden, false);
  assert.equal(globalThis.document.title, "Rome * — AltHistoryMap");
  setDirty(false);
  header.refresh();
  assert.equal(parts.mark.hidden, true);
  header.setNarrow(true);
  assert.equal(parts.edit.disabled, true);
  assert.equal(parts.note.hidden, false);
});

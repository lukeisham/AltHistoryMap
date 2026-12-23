import test from "node:test";
import assert from "node:assert/strict";
import { createMarkerInfo } from "../app/markerinfo.js";
import { FakeElement, fakeDocument } from "./fakedom.js";

function setup() {
  const doc = fakeDocument();
  const parts = Object.fromEntries(
    ["box", "name", "kind", "actions", "renameButton", "capitalButton", "colonyButton", "deleteButton", "closeButton", "stage"].map((part) => [
      part,
      new FakeElement("el", doc),
    ]),
  );
  globalThis.getComputedStyle = () => ({ marginLeft: "8px" });
  const info = createMarkerInfo(parts);
  const calls = [];
  info.onRename((id) => calls.push(["rename", id]));
  info.onCapital((id, on) => calls.push(["capital", id, on]));
  info.onColony((id, on) => calls.push(["colony", id, on]));
  info.onDelete((id) => calls.push(["delete", id]));
  return { ...parts, info, calls };
}

test("show names the marker and its kind, and offers city buttons only for a city", () => {
  const { info, name, kind, actions, capitalButton, renameButton } = setup();
  info.show({ marker: { id: 3, type: "city", name: "Rome", capital: true }, x: 10, y: 10, editable: true });
  assert.equal(name.textContent, "Rome");
  assert.equal(kind.textContent, "Capital");
  assert.equal(capitalButton.textContent, "Make city");
  assert.equal(actions.hidden, false);
  info.show({ marker: { id: 4, type: "flag", name: "" }, x: 10, y: 10, editable: false });
  assert.equal(name.textContent, "No name tag");
  assert.equal(renameButton.textContent, "Add name");
  assert.equal(capitalButton.hidden, true);
  assert.equal(actions.hidden, true);
});

test("each button acts on the shown marker, and nothing acts once the popover is hidden", () => {
  const { info, calls, box, renameButton, capitalButton, colonyButton, deleteButton, closeButton } = setup();
  info.show({ marker: { id: 3, type: "city", name: "Rome" }, x: 10, y: 10, editable: true });
  for (const button of [renameButton, capitalButton, colonyButton, deleteButton]) button.click();
  assert.deepEqual(calls, [["rename", 3], ["capital", 3, true], ["colony", 3, true], ["delete", 3]]);
  closeButton.click();
  assert.equal(box.hidden, true);
  assert.equal(info.isOpen(), false);
  deleteButton.click();
  assert.equal(calls.length, 4);
  assert.equal(info.hide(), false);
});

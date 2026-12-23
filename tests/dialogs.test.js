import test from "node:test";
import assert from "node:assert/strict";
import { createDialogs } from "../app/dialogs.js";
import { fakeDocument, fakeDialog } from "./fakedom.js";

function setup() {
  const dialog = fakeDialog(fakeDocument());
  dialog.addEventListener = (type, fn, options) => {
    const list = (dialog.listeners[type] ??= []);
    const once = (event) => {
      list.splice(list.indexOf(once), 1);
      fn(event);
    };
    list.push(options?.once ? once : fn);
  };
  dialog.close = (value) => {
    if (value !== undefined) dialog.returnValue = value;
    dialog.open = false;
    dialog.dispatch("close");
  };
  const find = (pred) => dialog.find(pred);
  return { dialog, dialogs: createDialogs(dialog), find };
}

const CHOICES = { title: "Restore?", body: "A copy was kept.", choices: [{ id: "restore", label: "Restore", primary: true }] };

test("choose resolves with the pressed button, and with null when it is dismissed", async () => {
  const { dialog, dialogs, find } = setup();
  const pressed = dialogs.choose(CHOICES);
  dialog.close(find((node) => node.textContent === "Restore").value);
  assert.equal(await pressed, "restore");
  const dismissed = dialogs.choose(CHOICES);
  find((node) => node.getAttribute("aria-label") === "Close").click();
  assert.equal(await dismissed, null);
});

test("askName previews the file name and returns the trimmed name, or null on Cancel", async () => {
  const { dialog, dialogs, find } = setup();
  const options = { title: "Save as", label: "Name", value: "Rome", confirmLabel: "Save", preview: (name) => `${name}.ahmap` };
  // The dialog focuses and selects the field as it opens.
  dialog.ownerDocument.createElement = ((make) => (tag) => Object.assign(make(tag), { select() {} }))(dialog.ownerDocument.createElement);
  const named = dialogs.askName(options);
  const input = find((node) => node.tagName === "input");
  const line = find((node) => node.className.includes("dialog-preview"));
  assert.equal(line.textContent, "File name: Rome.ahmap");
  input.value = "  Carthage ";
  input.dispatch("input");
  assert.equal(line.textContent, "File name:   Carthage .ahmap");
  dialog.close("ok");
  assert.equal(await named, "Carthage");
  const cancelled = dialogs.askName(options);
  find((node) => node.textContent === "Cancel").click();
  assert.equal(await cancelled, null);
});

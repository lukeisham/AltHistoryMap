import test from "node:test";
import assert from "node:assert/strict";
import { createNameField } from "../app/namefield.js";
import { FakeElement, fakeDocument } from "./fakedom.js";

function setup() {
  const doc = fakeDocument();
  const make = (tag) => new FakeElement(tag, doc);
  const [form, input, submit, cancelButton, stage] = ["form", "input", "button", "button", "main"].map(make);
  const at = {};
  form.style = { setProperty: (name, value) => (at[name] = value) };
  form.contains = (node) => node === input;
  input.select = () => {};
  const field = createNameField({ form, input, submit, cancelButton, stage });
  const ask = (extra = {}) => field.ask({ x: 9999, y: -5, value: "", confirmLabel: "Place", ...extra });
  return { field, form, input, submit, cancelButton, at, ask };
}

test("a submitted name is trimmed and returned, and the entry stays inside the map", async () => {
  const { field, form, input, submit, at, ask } = setup();
  const answer = ask();
  assert.equal(field.isOpen(), true);
  assert.equal(submit.textContent, "Place");
  assert.deepEqual(at, { "--at-x": "0", "--at-y": "0" });
  input.value = "  Carthage  ";
  form.dispatch("submit");
  assert.equal(await answer, "Carthage");
  assert.equal(form.hidden, true);
  assert.equal(field.isOpen(), false);
});

test("an empty name is refused unless it is allowed", async () => {
  const { field, form, ask } = setup();
  const refused = ask();
  form.dispatch("submit");
  assert.equal(field.isOpen(), true);
  const allowed = ask({ allowEmpty: true });
  assert.equal(await refused, null);
  form.dispatch("submit");
  assert.equal(await allowed, "");
});

test("Cancel, Escape and leaving the entry each abandon it", async () => {
  const { form, input, cancelButton, ask } = setup();
  const byButton = ask();
  cancelButton.click();
  const byEscape = ask();
  input.dispatch("keydown", { key: "Escape", stopPropagation() {} });
  const byLeaving = ask();
  form.dispatch("focusout", { relatedTarget: input });
  form.dispatch("focusout", { relatedTarget: null });
  assert.deepEqual(await Promise.all([byButton, byEscape, byLeaving]), [null, null, null]);
});

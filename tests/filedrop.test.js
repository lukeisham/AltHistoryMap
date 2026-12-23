import test from "node:test";
import assert from "node:assert/strict";
import { bindFileDrop } from "../app/filedrop.js";
import { FakeElement } from "./fakedom.js";

function setup() {
  const target = new FakeElement("body", {});
  const opened = [];
  bindFileDrop({ target, onFile: (file) => opened.push(file) });
  const send = (type, dataTransfer) => {
    let prevented = false;
    target.dispatch(type, { dataTransfer, preventDefault: () => (prevented = true) });
    return prevented;
  };
  return { opened, send };
}

test("a dropped file is opened and the browser is stopped from navigating to it", () => {
  const { opened, send } = setup();
  const dataTransfer = { types: ["Files"], files: ["first", "second"] };
  assert.equal(send("dragover", dataTransfer), true);
  assert.equal(dataTransfer.dropEffect, "copy");
  assert.equal(send("drop", dataTransfer), true);
  assert.deepEqual(opened, ["first"]);
});

test("a drag that carries no file is left to the page", () => {
  const { opened, send } = setup();
  for (const dataTransfer of [{ types: ["text/plain"], files: [] }, null]) {
    assert.equal(send("dragover", dataTransfer), false);
    assert.equal(send("drop", dataTransfer), false);
  }
  assert.deepEqual(opened, []);
});

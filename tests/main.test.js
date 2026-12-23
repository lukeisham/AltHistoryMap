// Runs the real start-up against the real page markup and data files, so a broken hand-off between
// modules fails here. main.js runs on import, so each run imports it under its own query string.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { FakeElement, fakeDocument } from "./fakedom.js";

const APP = new URL("../app/", import.meta.url);
const VOID = new Set(["input", "meta", "link", "br", "path", "circle"]);

// A space in a selector means "inside", which layerbar.js uses to reach a chip's buttons.
function findAll(from, selector) {
  const [first, ...rest] = selector.split(" ");
  const hits = from.findAll((node) => node !== from && matches(node, first));
  return rest.length ? hits.flatMap((hit) => findAll(hit, rest.join(" "))) : hits;
}

function matches(node, selector) {
  const [, tag, rest] = selector.match(/^([a-z]*)(.*)$/);
  if (tag && node.tagName !== tag) return false;
  return [...rest.matchAll(/\.([\w-]+)|\[([\w-]+)(?:="([^"]*)")?\]/g)].every(([, cls, attr, value]) =>
    cls ? node.className.split(" ").includes(cls) : attr in node.attrs && (value === undefined || node.attrs[attr] === value),
  );
}

// The fake canvas context lists only what the dialogs draw with; the map renderer calls more.
function anyContext() {
  const made = {
    createImageData: (w, h) => ({ width: w, height: h, data: new Uint8ClampedArray(w * h * 4) }),
    getImageData: (x, y, w, h) => ({ width: w, height: h, data: new Uint8ClampedArray(w * h * 4) }),
    measureText: (text) => ({ width: text.length * 6 }),
  };
  return new Proxy(made, { get: (target, key) => (key in target ? target[key] : () => {}) });
}

function element(tag, doc) {
  const node = new FakeElement(tag, doc);
  node.getContext = anyContext;
  node.removeAttribute = (name) => delete node.attrs[name];
  Object.defineProperty(node, "firstChild", { get: () => node.children[0] });
  node.querySelectorAll = (selector) => findAll(node, selector);
  node.querySelector = (selector) => node.querySelectorAll(selector)[0] ?? null;
  node.contains = (other) => node.find((child) => child === other) !== null;
  node.select = () => {};
  node.close = () => {};
  node.showModal = () => {};
  return node;
}

function page() {
  const doc = fakeDocument();
  doc.createElement = (tag) => element(tag, doc);
  doc.createElementNS = (namespace, tag) => element(tag, doc);
  const root = element("html", doc);
  const open = [root];
  const html = readFileSync(new URL("index.html", APP), "utf8");
  for (const [, closing, tag, attrs] of html.matchAll(/<(\/?)([a-z0-9]+)([^>]*?)\/?>/g)) {
    if (closing) {
      if (open.at(-1).tagName === tag) open.pop();
      continue;
    }
    const node = element(tag, doc);
    for (const [, name, value = ""] of attrs.matchAll(/([\w-]+)(?:="([^"]*)")?/g)) {
      node.setAttribute(name, value);
      if (name === "class") node.className = value;
      if (name === "value") node.value = value;
      if (name === "hidden") node.hidden = true;
      if (name.startsWith("data-")) node.dataset[name.slice(5).replace(/-(\w)/g, (_, c) => c.toUpperCase())] = value;
    }
    open.at(-1).append(node);
    if (!VOID.has(tag)) open.push(node);
  }
  Object.assign(doc, {
    body: root.querySelector("body"),
    querySelector: root.querySelector,
    addEventListener: () => {},
  });
  return doc;
}

async function start(run, fetchFile) {
  const doc = page();
  Object.assign(globalThis, {
    document: doc,
    window: { matchMedia: () => ({ matches: false, addEventListener() {} }), addEventListener() {}, devicePixelRatio: 1 },
    getComputedStyle: () => ({ getPropertyValue: () => "#000000", marginLeft: "0", marginTop: "0" }),
    requestAnimationFrame: () => 0,
    ResizeObserver: class {
      observe() {}
    },
    fetch: fetchFile,
    // Recovery would otherwise hold the test process open.
    setInterval: () => 0,
  });
  // Node has its own localStorage, which only warns until it is given a file.
  Object.defineProperty(globalThis, "localStorage", { configurable: true, value: { getItem: () => null, setItem() {} } });
  await import(`../app/main.js?${run}`);
  return (role) => doc.querySelector(`[data-role="${role}"]`);
}

async function until(done) {
  for (let i = 0; i < 300 && !done(); i++) await new Promise((resolve) => setTimeout(resolve, 20));
  assert.ok(done(), "start-up did not finish");
}

const readAppFile = async (url) => new Response(readFileSync(new URL(url, APP)));

test("start-up loads the map and fills the tools, symbols and scenario list", async (t) => {
  // No IndexedDB here: the app logs that and carries on, which is part of what is run.
  const errors = t.mock.method(console, "error", () => {});
  t.mock.method(console, "warn", () => {});
  const part = await start("ok", readAppFile);
  await until(() => part("scenarios").children.length > 0);
  assert.equal(part("message").textContent, "");
  assert.equal(part("map-name").textContent, "Untitled map");
  assert.ok(part("tools").children.length > 0);
  assert.ok(part("symbols").children.length > 0);
  assert.deepEqual(errors.mock.calls.map((call) => call.arguments[0]).filter((text) => !text.startsWith("recovery copy")), []);
});

test("a base map that will not load is reported on the page", async (t) => {
  t.mock.method(console, "error", () => {});
  t.mock.method(console, "warn", () => {});
  const part = await start("offline", async () => {
    throw new Error("offline");
  });
  await until(() => part("message").textContent.startsWith("Could not load"));
  assert.equal(part("tools").children.length, 0);
});

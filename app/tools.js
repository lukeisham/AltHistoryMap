// Which tools each layer offers and which key picks each tool. Pure data: toolpanel.js draws the
// buttons from it, keys.js reads TOOL_KEYS, state.js repairs the current tool after a layer switch.

export const TOOLS_BY_LAYER = {
  political: ["paint", "erase", "fill", "border", "city", "colony", "flag", "label", "symbol"],
  province: ["paint", "erase", "fill", "symbol"],
  culture: ["paint", "erase", "fill", "symbol"],
};

export const TOOL_KEYS = {
  P: "paint",
  E: "erase",
  F: "fill",
  B: "border",
  C: "city",
  O: "colony",
  G: "flag",
  L: "label",
  S: "symbol",
};

export const TOOL_LABELS = {
  paint: "Paint",
  erase: "Erase",
  fill: "Fill",
  border: "Border",
  city: "City",
  colony: "Colony",
  flag: "Flag",
  label: "Label",
  symbol: "Symbol",
};

export const TOOL_HINTS = {
  paint: "Colour land with the chosen colour",
  erase: "Return land to the bare map",
  fill: "Fill a connected area with the chosen colour",
  border: "Draw a border line on land",
  city: "Click the map to place a named city",
  colony: "Click the map to place a named colony",
  flag: "Click the map to place a named flag",
  label: "Click the map to place free text",
  symbol: "Click the map to place the chosen symbol",
};

/** One stroked path on a 24 x 24 box for each tool's button. */
export const TOOL_ICONS = {
  paint: "M18 3l3 3-9 9-3-3zM9 12c-3 0-4 2-4 4 0 2-1 3-2 4 4 1 9 0 9-5",
  erase: "M7 21h13M4 15l9-10 7 7-8 9H8z",
  fill: "M5 11l7-7 7 7-7 7zM5 11h14M20 16c1 2 2 3 0 4s-2-2 0-4",
  border: "M4 19c4-2 3-7 7-8s4-5 9-6M4 5h2M9 5h1M18 19h2M13 19h2",
  city: "M12 21a9 9 0 100-18 9 9 0 000 18zM12 15a3 3 0 100-6 3 3 0 000 6z",
  colony: "M12 4l9 16H3z",
  flag: "M5 21V4M5 5h13l-3 4 3 4H5",
  label: "M5 7V5h14v2M12 5v14M9 19h6",
  symbol: "M12 3l3 6 6 1-4 5 1 6-6-3-6 3 1-6-4-5 6-1z",
};

/** Tools that colour pixels while the pointer drags. */
export const STROKE_TOOLS = ["paint", "erase", "border"];
/** Stroke tools whose width follows the brush size. */
export const BRUSH_TOOLS = ["paint", "erase"];
/** Tools that put a marker on the map. */
export const PLACING_TOOLS = ["city", "colony", "flag", "label", "symbol"];
/** Placing tools whose marker may go without a name tag; a label is its text. */
export const NAME_TAG_TOOLS = ["city", "colony", "flag", "symbol"];

export const BRUSH_MIN = 1;
export const BRUSH_MAX = 16;

/**
 * The tool to use on a layer: the wanted one if the layer offers it, else the layer's first tool.
 * Null (nothing chosen, markers can be moved) stays null.
 * @param {string} layer
 * @param {string | null} tool
 * @returns {string | null}
 */
export function toolForLayer(layer, tool) {
  const offered = TOOLS_BY_LAYER[layer];
  if (!offered) {
    console.warn("tools: unknown layer", layer);
    return tool;
  }
  if (tool === null) return null;
  return offered.includes(tool) ? tool : offered[0];
}

/**
 * @param {string} tool
 * @returns {string | undefined} The key letter that picks the tool.
 */
export function keyForTool(tool) {
  return Object.keys(TOOL_KEYS).find((key) => TOOL_KEYS[key] === tool);
}

// The tool rail and its settings card. The tools offered follow the layer on screen; the card shows
// only the settings the chosen tool uses.

import { TOOLS_BY_LAYER, TOOL_LABELS, TOOL_HINTS, TOOL_ICONS, BRUSH_TOOLS, BRUSH_MIN, BRUSH_MAX, NAME_TAG_TOOLS, keyForTool } from "./tools.js";

const SVG_NS = "http://www.w3.org/2000/svg";
const NO_TOOL = { title: "Move", hint: "Drag a marker to move it" };

/**
 * @param {{
 *   toolsEl: HTMLElement,
 *   brushInput: HTMLInputElement,
 *   brushValue: HTMLElement,
 *   card: HTMLElement,
 *   cardTitle: HTMLElement,
 *   cardHint: HTMLElement,
 *   cardClose: HTMLButtonElement,
 *   cardOpen: HTMLButtonElement,
 *   brushSection: HTMLElement,
 *   symbolsSection: HTMLElement,
 *   flagsSection: HTMLElement,
 *   nameTagRow: HTMLElement,
 *   nameTagInput: HTMLInputElement,
 *   capitalRow: HTMLElement,
 *   capitalInput: HTMLInputElement,
 *   state: {get: () => object, set: (patch: object) => void, subscribe: Function}
 * }} deps `brushSection`, `symbolsSection` and `flagsSection` are shown only with the tools that use them; `nameTagRow` only for a tool
 *   whose marker may go without a name tag; `capitalRow` only for the City tool.
 * @returns {void}
 */
export function bindToolPanel({ toolsEl, brushInput, brushValue, card, cardTitle, cardHint, cardClose, cardOpen, brushSection, symbolsSection, flagsSection, nameTagRow, nameTagInput, capitalRow, capitalInput, state }) {
  const doc = toolsEl.ownerDocument;
  brushInput.min = String(BRUSH_MIN);
  brushInput.max = String(BRUSH_MAX);

  function icon(tool) {
    const svg = doc.createElementNS(SVG_NS, "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("class", "tool-icon");
    svg.setAttribute("aria-hidden", "true");
    const shape = doc.createElementNS(SVG_NS, "path");
    shape.setAttribute("d", TOOL_ICONS[tool]);
    svg.append(shape);
    return svg;
  }

  function showCard(shown) {
    card.hidden = !shown;
    cardOpen.hidden = shown;
  }

  function buildTools(layer) {
    const buttons = TOOLS_BY_LAYER[layer].map((tool) => {
      const key = keyForTool(tool);
      const button = doc.createElement("button");
      button.type = "button";
      button.className = "tool-button";
      button.dataset.tool = tool;
      button.title = TOOL_HINTS[tool];
      button.setAttribute("aria-label", TOOL_LABELS[tool]);
      if (key) button.setAttribute("aria-keyshortcuts", key);
      const name = doc.createElement("span");
      name.textContent = TOOL_LABELS[tool];
      button.append(icon(tool), name);
      if (key) {
        const hint = doc.createElement("kbd");
        hint.className = "tool-key";
        hint.textContent = key;
        button.append(hint);
      }
      button.addEventListener("click", () => {
        showCard(true);
        state.set({ tool });
      });
      return button;
    });
    toolsEl.replaceChildren(...buttons);
  }

  function syncPressed() {
    const { tool } = state.get();
    for (const button of toolsEl.children) button.setAttribute("aria-pressed", String(button.dataset.tool === tool));
  }

  function syncCard() {
    const { tool } = state.get();
    cardTitle.textContent = tool ? TOOL_LABELS[tool] : NO_TOOL.title;
    cardHint.textContent = tool ? TOOL_HINTS[tool] : NO_TOOL.hint;
    brushSection.hidden = !BRUSH_TOOLS.includes(tool);
    symbolsSection.hidden = tool !== "symbol";
    flagsSection.hidden = tool !== "flag";
  }

  function syncBrush() {
    const { brush, tool } = state.get();
    brushInput.value = String(brush);
    brushValue.textContent = `${brush} px`;
    brushInput.disabled = !BRUSH_TOOLS.includes(tool);
  }

  function syncNameTag() {
    const { tool, nameTag } = state.get();
    nameTagRow.hidden = !NAME_TAG_TOOLS.includes(tool);
    nameTagInput.checked = nameTag;
  }

  function syncCapital() {
    const { tool, capital } = state.get();
    capitalRow.hidden = tool !== "city";
    capitalInput.checked = capital;
  }

  brushInput.addEventListener("input", () => state.set({ brush: Number(brushInput.value) }));
  nameTagInput.addEventListener("change", () => state.set({ nameTag: nameTagInput.checked }));
  capitalInput.addEventListener("change", () => state.set({ capital: capitalInput.checked }));
  state.subscribe((value, changed) => {
    if (changed.includes("layer")) {
      buildTools(value.layer);
    }
    if (changed.includes("layer") || changed.includes("tool")) {
      syncPressed();
      syncCard();
    }
    if (changed.includes("brush") || changed.includes("tool")) syncBrush();
    if (changed.includes("nameTag") || changed.includes("tool")) syncNameTag();
    if (changed.includes("capital") || changed.includes("tool")) syncCapital();
  });

  const { layer } = state.get();
  cardClose.addEventListener("click", () => showCard(false));
  cardOpen.addEventListener("click", () => showCard(true));
  buildTools(layer);
  syncPressed();
  syncCard();
  syncBrush();
  syncNameTag();
  syncCapital();
}

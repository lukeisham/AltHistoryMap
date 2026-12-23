"""Checks the app guide, every module guide and modules.json against the code in both directions, and that the README stays short and human.

Each guide: Purpose within its cap and in its parts, Contents, Navigation and the right third heading.
modules.json: every path exists, every code file is in one module, every import and re-export crosses a declared
interface of a declared dependency, and the dependencies have no cycle. The third sections together:
every path they name exists; every boundary value the code holds (port, launcher entry, file magic,
storage keys, drag type, plane order, projection numbers, the live address) appears in them; and the
files a row says are wired together are wired that way in the browser modules. Each row lives in one
guide. Values come from the real modules, or for browser code that Python cannot import, from the
real source line that defines them.
"""

import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LUKEATRON = ROOT.parents[2]
APP = ROOT / "app"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "build"))
import build_scenarios  # noqa: E402
import raster  # noqa: E402
import serve  # noqa: E402

FILE_SUFFIXES = (".js", ".py", ".json", ".bin", ".css")
TREE_ROOTS = ("System/", "app/", "build/")
APP_SECTION_HEADING = "## Cross-app behaviour"
MODULE_SECTION_HEADING = "## Cross-module behaviour"
CODE_SUFFIXES = {".py", ".js", ".css", ".html", ".svg", ".command", ".sh"}
PURPOSE_MAX_WORDS = 150
PURPOSE_PARTS = ("**Input:**", "**Output:**", "**Essential functions:**")
JS_NAMES_FROM = re.compile(r'(?:import|export)\s*\{([^}]*)\}\s*from\s*"([^"]+)"', re.S)
README_MAX_LINES = 30
LIVE_URL = "https://lukeisham.github.io/AltHistoryMap/"
CLOUDFLARE_URL = "https://althistorymap.pages.dev/app/"
LAUNCHERS = ("Start AltHistoryMap.command",)


INDEX = json.loads((ROOT / "modules.json").read_text(encoding="utf-8"))
MODULES = {module["name"]: module for module in INDEX["modules"]}
FILE_OWNER = {file: module["name"] for module in INDEX["modules"] for file in module["files"]}
GUIDE_NAMES = ["app", *MODULES]


def guide_text(name: str = "app") -> str:
    return (ROOT / ("GUIDE.md" if name == "app" else MODULES[name]["guide"])).read_text(encoding="utf-8")


def third_heading(name: str) -> str:
    return APP_SECTION_HEADING if name == "app" else MODULE_SECTION_HEADING


def section_after(text: str, heading: str) -> str:
    start = text.index(heading)
    following = re.search(r"^## ", text[start + len(heading):], re.MULTILINE)
    return text[start : start + len(heading) + following.start()] if following else text[start:]


def section_of(name: str) -> str:
    """The third section of the app guide ("app") or of one module's guide."""
    return section_after(guide_text(name), third_heading(name))


def purpose_of(name: str = "app") -> str:
    return section_after(guide_text(name), "## Purpose")[len("## Purpose"):]


ALL_SECTIONS = "\n".join(section_of(name) for name in GUIDE_NAMES)
ALL_TEXT = "\n".join(guide_text(name) for name in GUIDE_NAMES)


def guide_section() -> str:
    """Every guide's third section together, for a check that does not care which guide holds a row."""
    return ALL_SECTIONS


def js_constant(source: Path, name: str) -> str | int | list[str]:
    """The literal a `const NAME = ...;` line holds. Browser modules cannot be imported here, so the defining line is read."""
    match = re.search(rf"^(?:export )?const {name} = (.+);$", source.read_text(encoding="utf-8"), re.MULTILINE)
    if match is None:
        raise AssertionError(f"no `const {name}` line in {source}")
    return json.loads(match.group(1))


def app_source(name: str) -> str:
    return (APP / name).read_text(encoding="utf-8")


def load_appservers():
    """The real supervisor module, loaded by path because System/Tools/ is not on the import path."""
    spec = importlib.util.spec_from_file_location("appservers", LUKEATRON / "System/Tools/appservers/appservers.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def imports(consumer: str, provider: str) -> bool:
    return f'from "./{provider}"' in app_source(consumer)


def table_rows() -> list[str]:
    return [line for name in GUIDE_NAMES for line in section_of(name).splitlines() if line.startswith("| ")]


def row_starting(section_or_cell: str, first_cell: str | None = None) -> str:
    """The one table row, in any guide, whose first cell begins with the given text. A row that two guides hold fails."""
    first_cell = section_or_cell if first_cell is None else first_cell
    rows = [line for line in table_rows() if line.startswith(f"| {first_cell}")]
    if len(rows) != 1:
        raise AssertionError(f"expected one guide row starting {first_cell!r}, found {len(rows)}")
    return rows[0]


def row_where(test) -> str:
    """The first table row, in any guide, that the test accepts."""
    for line in table_rows():
        if test(line):
            return line
    raise AssertionError("no guide row matches")


def js_constant_in_object(source: Path, name: str, key: str) -> str:
    """The string a `const NAME = { key: "value", ... }` line holds under key."""
    line = re.search(rf"^const {name} = (.+);$", source.read_text(encoding="utf-8"), re.MULTILINE)
    if line is None:
        raise AssertionError(f"no `const {name}` line in {source}")
    value = re.search(rf'\b{key}: "([^"]+)"', line.group(1))
    if value is None:
        raise AssertionError(f"`{name}` has no string {key}")
    return value.group(1)


def nation_value() -> str:
    """The cityColour value markers.js compares against, so the guide must use the same word."""
    match = re.search(r'scene\.cityColour !== "(\w+)"', app_source("markers.js"))
    if match is None:
        raise AssertionError("markers.js no longer tests scene.cityColour")
    return match.group(1)


def js_default(source: Path, function: str) -> str:
    """The default `url = "..."` argument of an exported function, read from source because browser modules cannot be imported here."""
    match = re.search(rf'function {function}\(url = "([^"]+)"\)', source.read_text(encoding="utf-8"))
    if match is None:
        raise AssertionError(f"`{function}` in {source} has no default url")
    return match.group(1)


def supporter_ids() -> list[str]:
    """The animal ids in supporters.js, read from source because the browser module cannot be imported here."""
    ids = re.findall(r'id: "(\w+)", label: "', app_source("supporters.js"))
    if not ids:
        raise AssertionError("no supporter ids found in supporters.js")
    return ids


def serve_options() -> list[str]:
    """The command-line flags serve.py accepts, read from its source because its parser is built inside run()."""
    flags = re.findall(r'add_argument\("(--[\w-]+)"', (ROOT / "serve.py").read_text(encoding="utf-8"))
    if not flags:
        raise AssertionError("serve.py declares no command-line options, or the scan is broken")
    return flags


def named_paths(section: str) -> list[str]:
    """Backticked tokens that name a file or a folder in the tree, skipping identifiers and MIME types."""
    tokens = re.findall(r"`([^`\s]+)`", section)
    paths = []
    for token in tokens:
        if token.startswith(TREE_ROOTS):
            paths.append(token)
        elif "/" not in token and token.endswith(FILE_SUFFIXES) and not token.startswith("."):
            paths.append(token)
    return paths


def path_exists(token: str) -> bool:
    if token.startswith("System/"):
        return (LUKEATRON / token).exists()
    if token.startswith(TREE_ROOTS):
        return (ROOT / token).exists()
    return any(ROOT.rglob(token))


def js_files() -> list[str]:
    return [file for file in FILE_OWNER if file.endswith(".js")]


def cross_module_uses(file: str) -> list[tuple[str, str]]:
    """(provider module, name) for each name `file` imports or re-exports from another module's file."""
    path = ROOT / file
    found = []
    for names, specifier in JS_NAMES_FROM.findall(path.read_text(encoding="utf-8")):
        target = (path.parent / specifier).resolve().relative_to(ROOT).as_posix()
        for name in (part.strip().split(" as ")[0] for part in names.split(",") if part.strip()):
            found.append((FILE_OWNER[target], name))
    return [use for use in found if use[0] != FILE_OWNER[file]]


def exported_names(module_name: str) -> set[str]:
    """The top-level names the module's JavaScript files export."""
    names: set[str] = set()
    for file in MODULES[module_name]["files"]:
        if not file.endswith(".js"):
            continue
        source = (ROOT / file).read_text(encoding="utf-8")
        names.update(re.findall(r"export\s+(?:async\s+)?(?:function|const|class|let)\s+(\w+)", source))
        for group in re.findall(r"export\s*\{([^}]*)\}", source):
            names.update(part.strip().split(" as ")[-1] for part in group.split(",") if part.strip())
    return names


def labelled_table(section: str, label: str) -> dict[str, set[str]]:
    """The two-column table that follows a bold label such as **Interface.**, as first cell to the set of names in the second."""
    block = section.split(label, 1)[1].split("\n**", 1)[0]
    table: dict[str, set[str]] = {}
    for line in block.splitlines():
        cells = [cell.strip() for cell in line.strip("|").split("|")] if line.startswith("| ") else []
        if len(cells) == 2 and not set(cells[0]) <= set("-: ") and cells[0] not in ("Name", "Module"):
            table[cells[0].strip("`")] = {part.strip().strip("`") for part in cells[1].split(",")}
    return table


class GuideShapeTest(unittest.TestCase):
    """Checks 4 and 8 of TEST-10 on the app guide and every module guide, and the Contents (CORE-6)."""

    def test_every_guide_opens_with_purpose_then_contents_then_navigation(self) -> None:
        for name in GUIDE_NAMES:
            with self.subTest(guide=name):
                headings = re.findall(r"^## (.+)$", guide_text(name), re.MULTILINE)
                self.assertEqual(headings, ["Purpose", "Contents", "Navigation", third_heading(name)[3:]])

    def test_contents_links_every_other_heading_in_order(self) -> None:
        for name in GUIDE_NAMES:
            with self.subTest(guide=name):
                found = re.findall(r"^\d+\. \[([^\]]+)\]\(#([^)]+)\)$", section_after(guide_text(name), "## Contents"), re.MULTILINE)
                self.assertEqual([label for label, _ in found], ["Navigation", third_heading(name)[3:]])
                for label, anchor in found:
                    self.assertEqual(anchor, label.lower().replace(" ", "-"))

    def test_purpose_is_found_within_the_cap_and_holds_its_parts_in_order(self) -> None:
        for name in GUIDE_NAMES:
            with self.subTest(guide=name):
                body = purpose_of(name)
                words = body.split()
                self.assertGreater(len(words), 20, "the Purpose section was not found, so the count is meaningless")
                self.assertLessEqual(len(words), PURPOSE_MAX_WORDS)
                positions = [body.find(part) for part in PURPOSE_PARTS]
                self.assertNotIn(-1, positions)
                self.assertEqual(sorted(positions), positions)
                self.assertGreater(len(body[: positions[0]].split()), 6, "Purpose must first say what the thing is for")

    def test_every_path_a_module_guide_names_exists(self) -> None:
        total = 0
        for name in MODULES:
            with self.subTest(guide=name):
                found = named_paths(section_of(name))
                total += len(found)
                self.assertEqual([token for token in found if not path_exists(token)], [])
        self.assertGreater(total, 20, "the path scan found almost nothing, so the scan is broken")

    def test_the_navigation_of_each_module_guide_names_every_file_it_owns(self) -> None:
        for name, module in MODULES.items():
            with self.subTest(guide=name):
                navigation = section_after(guide_text(name), "## Navigation")
                self.assertEqual([file for file in module["files"] if Path(file).name not in navigation], [])

    def test_the_app_navigation_draws_the_modules_index_the_guides_folder_and_every_module(self) -> None:
        navigation = section_after(guide_text(), "## Navigation")
        self.assertIn("modules.json", navigation)
        self.assertIn("guides/", navigation)
        for name in MODULES:
            self.assertRegex(navigation, rf"\b{name}\b", f"the app navigation does not draw {name}")


class ModulesIndexTest(unittest.TestCase):
    """Checks 5, 6 and 7 of TEST-10, and the guide tables of interface and use against the real imports."""

    def test_the_index_is_complete_and_every_listed_path_exists(self) -> None:
        self.assertIs(INDEX["complete"], True)
        for module in INDEX["modules"]:
            with self.subTest(module=module["name"]):
                self.assertNotIn(" and ", module["purpose"], "MOD-1: the purpose has no 'and'")
                self.assertTrue((ROOT / module["guide"]).is_file())
                self.assertEqual([file for file in module["files"] if not (ROOT / file).is_file()], [])

    def test_every_guide_on_disk_is_some_modules_guide(self) -> None:
        on_disk = {path.relative_to(ROOT).as_posix() for path in (ROOT / "guides").glob("*.md")}
        self.assertEqual(on_disk, {module["guide"] for module in INDEX["modules"]})

    def test_every_code_file_is_in_exactly_one_module(self) -> None:
        skipped = {"tests", "__pycache__", "_refactor", "guides", "source"}
        code = {
            path.relative_to(ROOT).as_posix()
            for path in ROOT.rglob("*")
            if path.is_file() and path.suffix in CODE_SUFFIXES and not skipped & set(path.relative_to(ROOT).parts)
        }
        listed = [file for module in INDEX["modules"] for file in module["files"]]
        self.assertEqual(len(listed), len(set(listed)), "a file is listed in two modules")
        self.assertEqual(code - set(listed), set(), "a code file belongs to no module")
        self.assertEqual(set(listed) - code, set())

    def test_every_cross_module_import_uses_a_declared_interface_of_a_declared_dependency(self) -> None:
        scanned = 0
        for file in js_files():
            for provider, name in cross_module_uses(file):
                scanned += 1
                with self.subTest(file=file, use=name):
                    self.assertIn(provider, MODULES[FILE_OWNER[file]]["depends_on"])
                    self.assertIn(name, MODULES[provider]["interface"])
        self.assertGreater(scanned, 150, "the import scan found almost nothing, so the scan is broken")

    def test_every_declared_interface_name_is_public_real_and_used_by_someone(self) -> None:
        used = {(provider, name) for file in js_files() for provider, name in cross_module_uses(file)}
        for module in INDEX["modules"]:
            with self.subTest(module=module["name"]):
                defined = exported_names(module["name"])
                for name in module["interface"]:
                    self.assertFalse(name.startswith("_"), f"{name} is private (MOD-3)")
                    self.assertIn(name, defined)
                    self.assertIn((module["name"], name), used)

    def test_every_declared_dependency_is_imported_by_some_file(self) -> None:
        for module in INDEX["modules"]:
            with self.subTest(module=module["name"]):
                imported = {provider for file in module["files"] if file.endswith(".js") for provider, _ in cross_module_uses(file)}
                self.assertEqual(imported, set(module["depends_on"]))

    def test_the_dependencies_have_no_cycle(self) -> None:
        state: dict[str, int] = {}

        def visit(name: str, trail: list[str]) -> None:
            if state.get(name) == 2:
                return
            self.assertNotEqual(state.get(name), 1, f"cycle: {' -> '.join(trail + [name])}")
            state[name] = 1
            for dependency in MODULES[name]["depends_on"]:
                self.assertIn(dependency, MODULES)
                visit(dependency, trail + [name])
            state[name] = 2

        for name in MODULES:
            visit(name, [])

    def test_each_guide_interface_table_lists_the_names_and_the_modules_that_import_them(self) -> None:
        actual: dict[str, dict[str, set[str]]] = {name: {} for name in MODULES}
        for file in js_files():
            for provider, name in cross_module_uses(file):
                actual[provider].setdefault(name, set()).add(FILE_OWNER[file])
        for name, module in MODULES.items():
            with self.subTest(module=name):
                if module["interface"]:
                    self.assertEqual(labelled_table(section_of(name), "**Interface.**"), actual[name])
                else:
                    self.assertEqual(actual[name], {})
                    self.assertIn("**Interface.** None", section_of(name))

    def test_each_guide_uses_table_lists_the_modules_and_the_names_it_imports(self) -> None:
        for name, module in MODULES.items():
            with self.subTest(module=name):
                actual: dict[str, set[str]] = {}
                for file in module["files"]:
                    if file.endswith(".js"):
                        for provider, used in cross_module_uses(file):
                            actual.setdefault(provider, set()).add(used)
                if module["depends_on"]:
                    self.assertEqual(labelled_table(section_of(name), "**Uses.**"), actual)
                else:
                    self.assertIn("**Uses.** No other module", section_of(name))

    def test_every_stylesheet_is_linked_from_the_page_and_reads_the_tokens(self) -> None:
        page = (APP / "index.html").read_text(encoding="utf-8")
        sheets = sorted(path for path in APP.glob("*.css"))
        self.assertGreater(len(sheets), 15, "the stylesheet scan found almost nothing, so the scan is broken")
        for sheet in sheets:
            with self.subTest(stylesheet=sheet.name):
                self.assertIn(f'href="{sheet.name}"', page)
                if sheet.name != "tokens.css":
                    self.assertIn("var(--", sheet.read_text(encoding="utf-8"))
        self.assertIn("`tokens.css`", section_of("style"))


class GuideBoundaryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.section = ALL_SECTIONS

    def test_every_named_path_exists(self) -> None:
        paths = named_paths(self.section)
        self.assertGreater(len(paths), 20, "the path scan found almost nothing, so the scan is broken")
        missing = [token for token in paths if not path_exists(token)]
        self.assertEqual(missing, [])

    def test_every_boundary_value_in_the_code_is_named(self) -> None:
        recovery = APP / "recovery.js"
        model = APP / "model.js"
        values = {
            "port": str(serve.PORT),
            "local address": serve.HOST,
            "Content-Security-Policy": "Content-Security-Policy",
            "drag type": js_constant(APP / "dragitem.js", "ITEM_TYPE"),
            "map file magic": js_constant(APP / "mapfile.js", "MAGIC"),
            "base map magic": js_constant(APP / "api.js", "BASEMAP_MAGIC"),
            "IndexedDB name": js_constant(recovery, "DB_NAME"),
            "IndexedDB store": js_constant(recovery, "STORE"),
            "IndexedDB key": js_constant(recovery, "KEY"),
            "localStorage key": js_constant(recovery, "PREFS_KEY"),
            "ground bits": " ".join(f"{bit}={js_constant(model, bit)}" for bit in ("LAND", "RIVER", "LAKE", "COAST")),
            "plane order": ", ".join(js_constant(model, "PLANE_NAMES")),
            "grid side": str(raster.N),
            "latitude clamp": str(raster.MAX_LAT),
            "river overlay threshold": str(js_constant(APP / "layerimage.js", "RIVER_MIN_WIDTH")),
            "default city dot colour": js_constant_in_object(recovery, "DEFAULT_PREFS", "cityColour"),
            "city dot by nation": nation_value(),
            "live address": LIVE_URL,
            "cloudflare address": CLOUDFLARE_URL,
            "crest transparent cell": f"`TRANSPARENT` ({js_constant(APP / 'crestcells.js', 'TRANSPARENT')})",
            "crest size": f"{js_constant(APP / 'crestcells.js', 'CREST_W')} x {js_constant(APP / 'crestcells.js', 'CREST_H')} cells",
            "crest limit": "`MAX_CRESTS`",
            "flag size": f"{js_constant(model, 'FLAG_W')} x {js_constant(model, 'FLAG_H')}",
            "legacy flag scale": f"`LEGACY_FLAG_SCALE` ({js_constant(model, 'LEGACY_FLAG_SCALE')})",
            "saved flag cells": str(js_constant(model, "FLAG_W") * js_constant(model, "FLAG_H")),
            "legacy flag cells": str(js_constant(model, "FLAG_W") * js_constant(model, "FLAG_H") // js_constant(model, "LEGACY_FLAG_SCALE") ** 2),
            "scenario source scale": f"`SOURCE_SCALE`",
            "flag picture scale": f"`FLAG_PNG_CELL` ({js_constant(APP / 'pngexport.js', 'FLAG_PNG_CELL')})",
            "crest picture scale": f"`CREST_PNG_CELL` ({js_constant(APP / 'pngexport.js', 'CREST_PNG_CELL')})",
            "flag zoom element": 'data-role="flag-zoom"',
            "map file crests key": "`crests`",
        }
        values.update({f"supporter {name}": f"`{name}`" for name in supporter_ids()})
        values.update({f"launcher {name}": f"`{name}`" for name in LAUNCHERS})
        values.update({f"server option {flag}": flag for flag in serve_options()})
        missing = {label: value for label, value in values.items() if value not in self.section}
        self.assertEqual(missing, {})

    def test_the_grid_and_projection_numbers_match_in_both_languages(self) -> None:
        self.assertEqual(js_constant(APP / "model.js", "N"), raster.N)
        self.assertEqual(js_constant(APP / "model.js", "MAX_LAT"), raster.MAX_LAT)

    def test_the_flag_grid_and_its_scale_match_in_both_languages(self) -> None:
        model = APP / "model.js"
        self.assertEqual((js_constant(model, "FLAG_W"), js_constant(model, "FLAG_H")), (build_scenarios.FLAG_W, build_scenarios.FLAG_H))
        self.assertEqual(js_constant(model, "LEGACY_FLAG_SCALE"), build_scenarios.SOURCE_SCALE)

    def test_lukeatron_files_that_point_at_the_app_agree_with_serve(self) -> None:
        ports = json.loads((LUKEATRON / "System/Apps/ports.json").read_text(encoding="utf-8"))["ports"]
        self.assertEqual(ports[str(serve.PORT)]["path"], "System/Apps/AltHistoryMap")
        catalog = json.loads((LUKEATRON / "System/Apps/Home/catalog.json").read_text(encoding="utf-8"))
        launch = catalog["apps"]["AltHistoryMap"]["launch"]
        self.assertEqual(launch, {"kind": "server", "entry": "serve.py", "port": serve.PORT})
        self.assertTrue((ROOT / launch["entry"]).is_file())

    def test_every_listed_scenario_has_its_map_file(self) -> None:
        scenarios = APP / "data" / "scenarios"
        listed = json.loads((scenarios / "index.json").read_text(encoding="utf-8"))
        missing = [entry["id"] for entry in listed if not (scenarios / f"{entry['id']}.ahmap").is_file()]
        self.assertEqual(missing, [])

    def test_layer_rules_reach_the_modules_the_row_names(self) -> None:
        row = row_starting("`layers.js`")
        for importer in ("state.js", "render.js", "recovery.js"):
            self.assertIn(f"`{importer}`", row)
            self.assertTrue(imports(importer, "layers.js"), f"{importer} does not import layers.js")
        for via_state in ("layerbar.js", "keys.js"):
            self.assertIn(f"`{via_state}`", row)
            self.assertNotIn('from "./layers.js"', app_source(via_state))
            self.assertIn("state.toggleView(", app_source(via_state))
        self.assertIn("`state.toggleView`", row)
        self.assertIn("`markers.js`", row)
        self.assertIn("`scene.layers`", row)
        self.assertIn("scene.layers", app_source("markers.js"))
        self.assertIn("layers: layersOnScreen(look)", app_source("render.js"))

    def test_every_look_has_a_drawing_loop_and_every_layer_shows_alone(self) -> None:
        layers_source = APP / "layers.js"
        views = js_constant(layers_source, "ALLOWED_VIEWS")
        self.assertTrue(all(len(view) == 1 for view in views), "a view shows more than one layer, which the guide says never happens")
        self.assertEqual(sorted(layer for view in views for layer in view), sorted(js_constant(APP / "model.js", "LAYERS")))
        looks_line = re.search(r"^export const LOOKS = (.+);$", layers_source.read_text(encoding="utf-8"), re.MULTILINE).group(1)
        looks = ["".join(view) for view in views] + re.findall(r'"(\w+)"', looks_line)
        drawing = app_source("layerimage.js")
        for look in looks:
            self.assertGreaterEqual(drawing.count(f'case "{look}":'), 2, f"layerimage.js has no loop for the {look} look")
        purpose = purpose_of()
        for layer in js_constant(APP / "model.js", "LAYERS"):
            self.assertIn(layer.capitalize(), purpose)

    def test_each_layer_offers_tools_and_no_layer_is_missing(self) -> None:
        offered = re.search(r"TOOLS_BY_LAYER = \{(.+?)\};", app_source("tools.js"), re.DOTALL).group(1)
        self.assertEqual(sorted(re.findall(r"^\s+(\w+):", offered, re.MULTILINE)), sorted(js_constant(APP / "model.js", "LAYERS")))

    def test_the_city_colour_choice_travels_from_the_button_to_the_dot(self) -> None:
        row = row_starting("`markers.js` |")
        for name in ("scene.cityColour", "renderer.setCityColour", "ahm.prefs", "cityColour"):
            self.assertIn(f"`{name}`", row)
        self.assertIn("cityColour", app_source("layerbar.js"))
        self.assertIn("renderer.setCityColour(", app_source("main.js"))
        render = app_source("render.js")
        self.assertIn("setCityColour(next)", render)
        self.assertRegex(render, r"cityColour,\n\s+political: model\.planes\.political")
        self.assertIn("cityColour", app_source("recovery.js"))
        self.assertIn("scene.cityColour", app_source("markers.js"))

    def test_the_change_notices_the_row_names_are_sent_and_handled(self) -> None:
        row = row_starting("`model.js`")
        model, render = app_source("model.js"), app_source("render.js")
        for shape in ("{layer, rect}", "{markers}", "{palette}", "{all}"):
            self.assertIn(f"`{shape}`", row)
        for key in ("layer", "rect", "markers", "palette", "all"):
            self.assertRegex(model, rf"\b{key}\b[:,]", f"model.js never sends {key}")
            self.assertIn(f"notice.{key}", render, f"render.js never reads {key}")

    def test_the_brush_and_its_outline_share_disc_offsets(self) -> None:
        self.assertIn("`discOffsets`", row_starting("`model.js`"))
        self.assertIn("export function discOffsets(", app_source("model.js"))
        self.assertIn("discOffsets(diameter)", app_source("model.js"))
        self.assertTrue(imports("viewport.js", "model.js") and "discOffsets" in app_source("viewport.js"))

    def test_no_interface_module_edits_the_map_except_through_the_editor(self) -> None:
        mutators = "beginStroke|strokeTo|endStroke|fill|addColour|addMarker|moveMarker|editMarker|deleteMarker|addDesign|updateDesign|addCrest|updateCrest|setCountry"
        direct = [path.name for path in sorted(APP.glob("*.js")) if path.name not in ("model.js", "editor.js") and re.search(rf"\bmodel\.({mutators})\(", path.read_text(encoding="utf-8"))]
        self.assertEqual(direct, [])
        self.assertIn("function editGate()", app_source("editor.js"))
        self.assertIn("`editGate()`", row_starting("interface modules"))

    def test_crest_choices_are_validated_by_the_one_validator_on_every_edit_and_every_read(self) -> None:
        row = row_starting("`crestcells.js`")
        for name in ("model.js", "mapfile.js", "flagcells.js", "flagdesigner.js", "crestmaker.js", "creststrip.js", "crests.js", "normaliseCrest", "renderCrest", "stampCrest"):
            self.assertIn(f"`{name}`", row)
        self.assertTrue(imports("model.js", "crestcells.js") and imports("mapfile.js", "crestcells.js") and imports("flagcells.js", "crestcells.js"))
        self.assertIn("normaliseCrest(crest, model.palette.length)", app_source("model.js"))
        self.assertIn("normaliseCrest(crest, palette.length)", app_source("mapfile.js"))
        self.assertIn("stampCrest(cells, (shieldOnly ? shields : crests)[crestIndex]", app_source("flagdesigner.js"))
        self.assertIn("`renderShieldOnly`", row)
        supporter_keys = [f"supporter{side}{suffix}" for side in ("Left", "Right") for suffix in ("", "Colour", "Facing")]
        for key in ("compartment", "ribbon", "compartmentColour", "ribbonColour"):
            self.assertIn(f"`{key}`", row)
            self.assertIn(f'"{key}"', app_source("crestcells.js"), f"normaliseCrest no longer handles {key}")
        for key in js_constant(APP / "crestcells.js", "COLOUR_KEYS") + js_constant(APP / "crestcells.js", "CHOICE_KEYS") + supporter_keys:
            self.assertIn(f"`{key}`", row)
        for key in supporter_keys:
            self.assertIn(f"supporter${{side}}", app_source("crestcells.js"), f"normaliseCrest no longer handles {key}")
        for option in re.findall(r'\{ id: "(\w+)", label: "', "".join(re.findall(r"export const (?:FACINGS|COMPARTMENTS|RIBBONS) = \[.*?\n\];", app_source("crestcells.js"), re.DOTALL))):
            self.assertIn(f"`{option}`", row)
        self.assertIn("`MAX_CRESTS`", row_starting("`model.js`"))

    def test_a_map_file_without_crests_still_opens(self) -> None:
        row = row_starting("`mapfile.js` | `model.js`")
        self.assertIn("`crests`", row)
        self.assertIn("h.crests ?? []", app_source("mapfile.js"))
        self.assertIn("`countries`", row)
        self.assertIn("h.countries ?? []", app_source("mapfile.js"))
        for number in (js_constant(APP / "mapfile.js", "MAGIC"), "(1)"):
            self.assertIn(number, row)
        self.assertIn("format: 1", app_source("mapfile.js"))

    def test_a_map_with_its_own_base_map_is_one_more_plane_and_goes_through_model_replace(self) -> None:
        row = row_starting("`mapfile.js` | `actions.js`")
        for name in ("customBase", "sixth", "base"):
            self.assertIn(name, row)
        self.assertIn("header.customBase = true", app_source("mapfile.js"))
        self.assertIn("h.customBase", app_source("mapfile.js"))
        replace_row = row_starting("`replace`, `startOver`")
        for name in ("customBase", "startOver", "snapshot"):
            self.assertIn(name, replace_row)
        self.assertIn("base.set(data.base ?? worlds.get(wanted))", app_source("model.js"))
        self.assertIn("rivers.reset()", app_source("render.js"))
        saving_row = row_starting("`actions.js` | `sandbox.js`")
        for name in ("saveBaseMap", "startOnBase", "model.startOver"):
            self.assertIn(name, saving_row)
            self.assertIn(name.split(".")[-1], app_source("actions.js"))
        sandbox_row = row_starting("`sandbox.js` | `main.js`")
        for name in ("createSandbox", "saveBase", "useBase", "actions.saveBaseMap", "actions.startOnBase"):
            self.assertIn(name, sandbox_row)
        self.assertIn("createSandbox({ dialog: part(\"sandbox\"), saveBase: actions.saveBaseMap, useBase })", app_source("main.js"))
        self.assertIn('data-role="sandbox"', (APP / "index.html").read_text(encoding="utf-8"))
        self.assertIn('href="sandbox.css"', (APP / "index.html").read_text(encoding="utf-8"))

    def test_the_sandbox_is_a_whole_window_page_and_its_rivers_are_land_pixels_with_the_river_bit(self) -> None:
        page_row = row_starting("`sandbox.js` | `sandbox.css`")
        for name in ("sb-page", ".sb-sheet", "min(100cqw, 100cqh)", "Create by ocean", "Create by border", 'data-role="sandbox"'):
            self.assertIn(name, page_row)
        self.assertIn('dialog.className = "fd sb-page"', app_source("sandbox.js"))
        self.assertIn('canvas.node.style.width = "min(100cqw, 100cqh)"', app_source("sandbox.js"))
        for label in ("Create by ocean", "Create by border"):
            self.assertIn(f'"{label}"', app_source("sandbox.js"))
        css = app_source("sandbox.css")
        self.assertIn(".sb-page {", css)
        self.assertRegex(css, r"\.sb-sheet \{[^}]*container-type: size")
        river_row = row_starting("`sandboxcells.js` | `model.js`")
        widths = re.search(r"export const RIVER_WIDTHS = \{ narrow: (\d+), wide: (\d+) \};", app_source("sandboxcells.js"))
        self.assertIsNotNone(widths, "RIVER_WIDTHS was not found in sandboxcells.js")
        self.assertIn(f"`narrow` {widths.group(1)}, `wide` {widths.group(2)}", river_row)
        for name in ("discOffsets(RIVER_WIDTHS[width])", "`RIVER`", "`LAND`"):
            self.assertIn(name, river_row)
        self.assertIn("if (base[y * n + x] & LAND) base[y * n + x] |= RIVER;", app_source("sandboxcells.js"))
        terms_row = row_starting("`terms.js`")
        sandbox_ids = re.findall(r'^  "sandbox:(\w+)"', app_source("terms.js"), re.MULTILINE)
        self.assertGreater(len(sandbox_ids), 10, "the Sandbox term scan found almost nothing")
        listed = re.search(r"`sandbox` \(([^)]*?): the hover text", terms_row)
        self.assertIsNotNone(listed, "the guide's Sandbox term list was not found")
        self.assertEqual(re.findall(r"`(\w+)`", listed.group(1)), sandbox_ids)

    def test_countries_are_validated_by_the_one_validator_and_keep_the_fields_the_guide_names(self) -> None:
        row = row_starting("`countrydata.js`")
        for name in ("model.js", "mapfile.js", "countries.js", "countryfacts.js", "normaliseCountry", "colourNameFor", "alignmentpools.js", "stampCrest"):
            self.assertIn(f"`{name}`", row)
        blank = re.search(r"return \{ colour, (.+) \};", app_source("countrydata.js"))
        self.assertIsNotNone(blank, "blankCountry no longer returns its fields in one line")
        for key in ("colour", "name", "ruler", "government", "motto", "currency", "demonym", "alignment", "flag", "crest"):
            self.assertIn(f"`{key}`", row)
            self.assertIn(key, "colour, " + blank.group(1))
        self.assertTrue(imports("model.js", "countrydata.js") and imports("mapfile.js", "countrydata.js"))
        self.assertIn("normaliseCountry({", app_source("model.js"))
        self.assertIn("normaliseCountry(country, palette.length", app_source("mapfile.js"))
        self.assertIn("setCountry(colour, patch)", row_starting("`model.js`"))

    def test_the_nine_alignment_ids_and_the_generators_are_named_and_driven_by_the_dialog(self) -> None:
        ids = re.findall(r'\{ id: "([a-z-]+)", label: "', app_source("alignmentpools.js"))
        self.assertEqual(len(ids), 9)
        pools = row_starting("`alignmentpools.js`")
        for alignment in ids:
            self.assertIn(f"`{alignment}`", pools)
        self.assertTrue(imports("namegen.js", "alignmentpools.js") and imports("countrydata.js", "alignmentpools.js"))
        generators = row_starting("`namegen.js`")
        for name in ("makeGovernment", "makeName", "makeRuler", "makeMotto", "makeDemonym", "generateAll", "rng", "Math.random"):
            self.assertIn(name, generators)
            if name.startswith("make") or name == "generateAll":
                self.assertIn(f"export function {name}(", app_source("namegen.js"))
        for shape in ("A et B", "Pro B", "A ante omnia"):
            self.assertIn(f"`{shape}`", generators)
        self.assertTrue(imports("countryfacts.js", "namegen.js"))
        self.assertIn("rng: Math.random", app_source("main.js"))

    def test_countries_open_from_three_places_and_take_drops_from_two(self) -> None:
        row = row_starting("`countries.js`")
        for name in ("main.js", "stage.js", "palette.js", "dropOnLand", "dropOnColour", "editor.setCountry", "country-facts-open", str(js_constant(APP / "stage.js", "FACTS_DELAY_MS"))):
            self.assertIn(name, row)
        main = app_source("main.js")
        self.assertIn("createCountries({", main)
        self.assertEqual(main.count("countries,"), 2, "main.js must hand countries to the stage and the palette")
        self.assertIn('part("country-facts-open")', main)
        self.assertIn('data-role="country-facts-open"', (APP / "index.html").read_text(encoding="utf-8"))
        self.assertIn('data-role="country-facts"', (APP / "index.html").read_text(encoding="utf-8"))
        self.assertIn('href="countryfacts.css"', (APP / "index.html").read_text(encoding="utf-8"))
        for source, call in (("stage.js", "countries.showAt("), ("stage.js", "countries.dropOnLand("), ("palette.js", "countries.dropOnColour("), ("palette.js", "countries.open(")):
            self.assertIn(call, app_source(source))
        self.assertIn("editor.setCountry(", app_source("countries.js"))
        self.assertIn("setCountry(colour, patch)", app_source("editor.js"))

    def test_picked_colours_and_pictures_reach_the_page_through_main(self) -> None:
        row = row_where(lambda line: line.startswith("| `flagdesigner.js`, `crestmaker.js`"))
        main = app_source("main.js")
        self.assertIn("const addColour = (hex) => shownIndex(hex) ?? editor.addColour(hex);", main)
        self.assertEqual(main.count("addColour,"), 2, "main.js must hand addColour to both dialogs")
        self.assertIn("getCrests: () => model.crests.map(renderCrest)", main)
        self.assertIn("getShields: () => model.crests.map(renderShieldOnly)", main)
        self.assertEqual(main.count("saveBlob: downloadBlob"), 2)
        for name in ("addColour(hex)", "getCrests", "getShields", "saveBlob", "downloadBlob", "editor.addColour"):
            self.assertIn(f"`{name}`", row)
        for dialog in ("flagdesigner.js", "crestmaker.js"):
            self.assertIn("cellsToPng(", app_source(dialog))
            self.assertTrue(imports(dialog, "pngexport.js"))
        pictures = row_starting("`pngexport.js`")
        for name in ("flagdesigner.js", "crestmaker.js", "flagzoom.js", "creststrip.js", "designs.js", "crests.js"):
            self.assertIn(f"`{name}`", pictures)
        self.assertTrue(imports("flagzoom.js", "pngexport.js") and imports("creststrip.js", "pngexport.js"))
        self.assertIn("-flag", app_source("designs.js"))
        self.assertIn("-crest", app_source("crests.js"))

    def test_supporters_reach_crestcells_and_the_crest_maker_lists_them(self) -> None:
        row = row_starting("`supporters.js`")
        for name in ("crestcells.js", "SUPPORTERS", "rasterSupporter(id)", "BODY", "EYE", *supporter_ids()):
            self.assertIn(f"`{name}`", row)
        self.assertTrue(imports("crestcells.js", "supporters.js"))
        self.assertIn("rasterSupporter(animalId)", app_source("crestcells.js"))
        self.assertIn("options: SUPPORTERS", app_source("crestmaker.js"))

    def test_term_pop_ups_are_bound_by_both_dialogs_and_every_group_is_named(self) -> None:
        row = row_starting("`terms.js`")
        for name in ("termtip.js", "crestmaker.js", "flagdesigner.js", "termFor", "bindTermTips(dialog)", "data-term"):
            self.assertIn(f"`{name}`" if name.endswith(".js") else name, row)
        self.assertTrue(imports("termtip.js", "terms.js"))
        for dialog in ("flagdesigner.js", "crestmaker.js", "countryfacts.js", "sandbox.js"):
            self.assertTrue(imports(dialog, "termtip.js"))
            self.assertIn("bindTermTips(dialog)", app_source(dialog))
        groups = set(re.findall(r'^  "(\w+):', app_source("terms.js"), re.MULTILINE))
        self.assertGreater(len(groups), 8, "the group scan found almost nothing")
        for group in groups:
            self.assertIn(f"`{group}`", row)
        self.assertIn('href="termtip.css"', (APP / "index.html").read_text(encoding="utf-8"))

    def test_placed_flags_and_thumbnails_draw_from_flag_blocks(self) -> None:
        row = row_starting("`flagblocks.js`")
        for name in ("markers.js", "flagstrip.js", "flagzoom.js"):
            self.assertIn(f"`{name}`", row)
        self.assertTrue(imports("markers.js", "flagblocks.js") and imports("flagstrip.js", "flagblocks.js"))
        self.assertIn("flagBlocks(", app_source("markers.js"))
        self.assertIn("flagBlocks(", app_source("flagstrip.js"))

    def test_an_older_flag_is_scaled_up_when_a_map_opens(self) -> None:
        row = row_where(lambda line: line.startswith("| `FLAG_W`, `FLAG_H`"))
        for name in ("mapfile.js", "flagcells.js", "upscaleLegacyFlag"):
            self.assertIn(name, row)
        self.assertTrue(imports("mapfile.js", "flagcells.js"))
        self.assertIn("upscaleLegacyFlag(design)", app_source("mapfile.js"))

    def test_the_flag_zoom_is_shown_by_the_stage_and_the_flag_list_and_hidden_again(self) -> None:
        row = row_starting("`flagzoom.js`")
        for name in ("stage.js", "flagstrip.js", "main.js"):
            self.assertIn(f"`{name}`", row)
        main = app_source("main.js")
        self.assertIn("createFlagZoom({", main)
        self.assertEqual(main.count("flagZoom,"), 2, "main.js must hand flagZoom to the stage and the flag list")
        self.assertIn('data-role="flag-zoom"', (APP / "index.html").read_text(encoding="utf-8"))
        for source in ("stage.js", "flagstrip.js"):
            self.assertIn("flagZoom.show(", app_source(source))
            self.assertIn("flagZoom.hide(", app_source(source))

    def test_the_publish_workflow_mirrors_the_app_folder_after_the_tests_and_keeps_private_and_public_only_files_apart(self) -> None:
        row = row_where(lambda line: line.startswith("| `.github/workflows/publish-althistorymap.yml`"))
        workflow = (LUKEATRON / ".github/workflows/publish-althistorymap.yml").read_text(encoding="utf-8")
        for name in ("PUBLIC_REPO_TOKEN", "lukeisham/AltHistoryMap", "System/Apps/AltHistoryMap", "issues.md", "index.html", ".nojekyll", CLOUDFLARE_URL):
            self.assertIn(name, row)
        self.assertIn("secrets.PUBLIC_REPO_TOKEN", workflow)
        self.assertIn("repository: lukeisham/AltHistoryMap", workflow)
        for excluded in ("issues.md", "index.html", ".nojekyll"):
            self.assertIn(f"--exclude /{excluded}", workflow)
        self.assertNotRegex(workflow, r"--exclude (?!/)(issues\.md|index\.html|\.nojekyll)", "an unanchored exclude would also skip app/index.html")
        self.assertLess(workflow.index("node --test"), workflow.index("rsync"), "the tests must run before anything is mirrored")
        self.assertIn('paths: ["System/Apps/AltHistoryMap/**"]', workflow)

    def test_the_drag_payload_module_is_used_by_both_ends(self) -> None:
        row = row_where(lambda line: "`dragitem.js`" in line)
        for name in ("symbols.js", "flagstrip.js", "creststrip.js", "stage.js", "palette.js", "countryfacts.js"):
            self.assertIn(f"`{name}`", row)
            self.assertTrue(imports(name, "dragitem.js"), f"{name} does not import dragitem.js")
        self.assertIn('kind: "crest"', app_source("creststrip.js"))

    def test_glyphs_reach_the_modules_the_row_names(self) -> None:
        row = row_starting("`app/glyphs.js`")
        for name in ("build_scenarios.py", "editor.js", "main.js", "mapfile.js", "symbols.js", "render.js", "markers.js"):
            self.assertIn(f"`{name}`", row)
        self.assertIn("glyphs.js", (ROOT / "build" / "build_scenarios.py").read_text(encoding="utf-8"))
        self.assertTrue(imports("editor.js", "glyphs.js") and imports("main.js", "glyphs.js"))
        main = app_source("main.js")
        self.assertIn("glyphIds", main)
        self.assertIn("glyphs: GLYPHS", main)
        self.assertIn("createGlyphLibrary(glyphs)", app_source("render.js"))
        self.assertIn('"solid": true', app_source("glyphs.js"))
        self.assertIn("`solid`", row)

    def test_each_launcher_exists_and_runs_serve_py(self) -> None:
        for name in LAUNCHERS:
            launcher = ROOT / name
            self.assertTrue(launcher.is_file(), f"{name} is missing")
            self.assertIn("serve.py", launcher.read_text(encoding="utf-8"))

    def test_the_app_loads_only_relative_urls_so_it_works_under_the_pages_sub_path(self) -> None:
        row = row_where(lambda line: "GitHub Pages" in line)
        for name in ("index.html", ".nojekyll"):
            self.assertIn(f"`{name}`", row)
        self.assertTrue((APP / "index.html").is_file())
        root_absolute = re.compile(r"""(?:src|href|action)=["']/|url\(\s*["']?/|fetch\(\s*["'`]/""")
        offenders = [path.name for path in sorted(APP.glob("*.*")) if path.suffix in (".html", ".css", ".js") and root_absolute.search(path.read_text(encoding="utf-8"))]
        self.assertEqual(offenders, [])
        for url in (js_default(APP / "api.js", "loadBasemap"), js_default(APP / "api.js", "loadScenarioIndex")):
            self.assertFalse(url.startswith("/"), f"{url} is root-absolute")
            self.assertIn(url.split("/")[0] + "/", row)



    def test_zoom_levels_come_from_one_table_that_the_guide_states(self) -> None:
        row = row_starting("`markers.js` |")
        viewport = app_source("viewport.js")
        for key, pair in (("flag", "1.2 to 1.6"), ("countryName", "2.0 to 2.6"), ("capital", "3.0 to 3.6"), ("city", "4.2 to 5.0")):
            numbers = pair.replace(" to ", ", ")
            self.assertIn(f"{key}: [{numbers}]", viewport)
            self.assertIn(pair, row)
        self.assertIn("ZOOM_FADES", app_source("markers.js"))
        self.assertIn("ZOOM_FADES", app_source("countrylabels.js"))
        self.assertTrue(imports("markers.js", "viewport.js") and imports("countrylabels.js", "viewport.js"))

    def test_the_eye_dropper_button_is_placed_by_the_palette_and_both_dialogs(self) -> None:
        row = row_starting("`eyedropper.js`")
        for name in ("palette.js", "flagdesigner.js", "crestmaker.js", "createEyeDropperButton", "window.EyeDropper", "swatch-eyedropper", "fd-swatch-eyedropper", "eyedropper-icon", "buttons.css", "tool:eyedropper", "terms.js", "shownColourIndex", "addColour"):
            self.assertIn(name, row)
        for module in ("palette.js", "flagdesigner.js", "crestmaker.js"):
            self.assertTrue(imports(module, "eyedropper.js"), module)
            self.assertIn("createEyeDropperButton(", app_source(module))
        self.assertIn(".eyedropper-icon", (APP / "buttons.css").read_text(encoding="utf-8"))
        self.assertIn('"tool:eyedropper"', app_source("terms.js"))

    def test_lakes_draw_like_the_sea_and_only_rivers_in_the_river_colour(self) -> None:
        row = row_where(lambda line: "`render.js`, `layerimage.js`" in line)
        for name in ("RIVER bit", "river colour", "sea colour", "lake", "COAST"):
            self.assertIn(name, row)
        self.assertIn("if (bits & RIVER) ground[bits] = packed.water;", app_source("layerimage.js"))
        basemap = (ROOT / "build" / "build_basemap.py").read_text(encoding="utf-8")
        self.assertIn("wet = ~row & land_mask", basemap)

    def test_the_colony_tool_places_a_colony_city_and_make_city_clears_it(self) -> None:
        row = row_starting("`markers.js` |")
        for name in ("Colony tool", "tools.js", "key `O`", "editor.js", "Make city", "markerinfo.js", "editor.setColony"):
            self.assertIn(name, row)
        tools = app_source("tools.js")
        self.assertIn('O: "colony"', tools)
        self.assertRegex(tools, r'political: \[[^\]]*"city", "colony", "flag"')
        self.assertIn('type: tool === "colony" ? "city" : tool', app_source("editor.js"))
        self.assertIn("editor.setColony(id, colony)", app_source("stage.js"))

    def test_country_names_travel_from_the_button_through_the_renderer_to_the_picture(self) -> None:
        row = row_starting("`countrylabels.js` |")
        for name in ("render.js", "findRegions(political, n, representative)", "representativeColours(palette)", "layerimage.js", "drawCountryNames", "scene.countryRegions", "countryNames", "renderer.setCountryNames", "ahm.prefs", 'data-action="country-names"', "layerbar.js", "main.js", "countrydata.js"):
            self.assertIn(name, row)
        render = app_source("render.js")
        self.assertTrue(imports("render.js", "countrylabels.js") and imports("countrylabels.js", "countrydata.js"))
        self.assertIn("countryRegions: countryNames && look === \"political\" ? regionsNow(deadline) : null", render)
        self.assertIn("drawCountryNames(ctx, scene)", render)
        self.assertIn("setCountryNames(on)", render)
        self.assertIn("renderer.setCountryNames(", app_source("main.js"))
        self.assertIn('data-action="country-names"', (APP / "index.html").read_text(encoding="utf-8"))
        self.assertIn('[data-action="country-names"]', app_source("layerbar.js"))
        self.assertIn("countryNames", app_source("recovery.js"))
        for kind in ("`all`", "`palette`"):
            self.assertIn(kind, row)
        self.assertIn("representativeColours(model.palette)", render)
        self.assertEqual(js_constant(APP / "countrylabels.js", "MIN_AREA_CELLS"), 4)
        self.assertIn("under four samples", row)
        self.assertEqual(js_constant(APP / "countrylabels.js", "MIN_SIZE"), 10)
        self.assertIn(f"below {js_constant(APP / 'countrylabels.js', 'MIN_SIZE')} screen pixels", row)
        self.assertIn(f"about {js_constant(APP / 'countrylabels.js', 'SAMPLES_PER_SIDE')} samples", row)

    def test_the_navigation_tree_names_only_real_top_level_files_and_folders(self) -> None:
        text = guide_text()
        tree = section_after(text, "## Navigation")
        top = re.findall(r"(?m)^[├└]── (.+?)(?:\s{2,}.*)?$", tree)
        self.assertGreaterEqual(len(top), 7)
        names = [name.strip() for entry in top for name in entry.split(" · ")]
        missing = [name for name in names if not (ROOT / name.rstrip("/")).exists()]
        self.assertEqual(missing, [])
        for folder in ("app", "build", "tests"):
            self.assertIn(f"{folder}/", names)
        data = APP / "data"
        for name in ("basemap.bin", "LUCIDE-LICENSE.txt", "scenarios"):
            self.assertTrue((data / name).exists(), name)

    def test_every_pop_up_has_a_close_button_as_the_guide_says(self) -> None:
        row = row_starting("`dialogparts.js`, `dialogs.js`, `markerinfo.js` |")
        parts = app_source("dialogparts.js")
        self.assertRegex(parts, r"function closeButton\(onClick\) \{[^}]*setAttribute\(\"aria-label\", \"Close\"\)")
        self.assertIn("fd-close", parts)
        self.assertIn('close.setAttribute("aria-label", "Close");', app_source("dialogs.js"))
        self.assertIn('"btn dialog-close"', app_source("dialogs.js"))
        self.assertIn('data-role="info-close"', (APP / "index.html").read_text(encoding="utf-8"))
        self.assertIn('closeButton: part("info-close")', app_source("main.js"))
        for name in ("flagdesigner.js", "crestmaker.js", "countryfacts.js"):
            self.assertIn("closeButton", app_source(name), f"{name} has no close button")
        for fragment in ("`closeButton`", "`fd-close`", "`dialog-close`", '`data-role="info-close"`'):
            self.assertIn(fragment, row)

    def test_symbols_default_names_and_straight_names_are_stated_as_the_code_holds_them(self) -> None:
        labels = row_starting("`countrylabels.js` |")
        self.assertIn("every name is straight", labels)
        self.assertNotRegex(app_source("countrylabels.js"), r"(?i)island|coast|landmass|rotate")
        self.assertNotIn("island", labels.lower())
        self.assertIn("`tiny` region", labels)
        self.assertIn("SINGLE_PIXEL_K", labels)
        self.assertIn("regionSearch(model.planes.political, n, representativeColours(model.palette))", app_source("render.js"))
        self.assertIn("symbolAlpha(z)", row_starting("`markers.js` |"))
        self.assertIn("symbolAlpha(z) <= 0", app_source("markers.js"))
        names = row_starting("`countrydata.js`")
        self.assertIn("`defaultColourName(palette, colour)`", names)
        self.assertIn("countryName(country, palette, colour)", app_source("countrydata.js").replace("export function ", ""))

    def test_a_relationship_is_stored_mixed_toward_white_on_the_political_look_and_chosen_by_right_click(self) -> None:
        row = row_starting("`countrydata.js`")
        source = app_source("countrydata.js")
        for relation, share in (("client", "0.25"), ("dominion", "0.5"), ("colony", "0.8")):
            self.assertRegex(source, rf'id: "{relation}", label: "[A-Za-z ]+", share: {share}')
            self.assertIn(share, row)
        for name in ("relation", "overlord", "relationLoops"):
            self.assertIn(f"`{name}", row)
        self.assertTrue(imports("layerimage.js", "countrydata.js") and imports("model.js", "countrydata.js") and imports("countries.js", "countrydata.js"))
        self.assertIn("relationLoops(model.countries, colour, clean.overlord)", app_source("model.js"))
        self.assertIn("relationLoops(countries, country.colour, country.overlord)", app_source("mapfile.js"))
        self.assertIn("shown[colour] = mixColour(palette[colour], WHITE, share)", app_source("layerimage.js"))
        self.assertIn("src.shown[src.political[i]]", app_source("layerimage.js"))
        self.assertIn("} else if (notice.countries) {", app_source("render.js"))
        self.assertIn("no relationship control", row_starting("`countries.js`"))
        self.assertNotIn("Relationship", app_source("countryfacts.js"))
        self.assertNotIn("others", app_source("countries.js"))

    def test_right_click_on_land_opens_the_relationship_menu_through_the_stage(self) -> None:
        row = row_starting("`relations.js`")
        menu = row_starting("`relationmenu.js`")
        for name in ("stage.js", "relationmenu.js", "main.js", "nearestCapitalColour", "coloursTouch", "relationLoops", "editor.setCountry(colour, {relation, overlord})", "termFor"):
            self.assertIn(name, row)
        self.assertEqual(js_constant(APP / "stage.js", "RIGHT_BUTTON"), 2)
        self.assertIn("relations.menuAt(pixelAt(done.start), done.start)", app_source("stage.js"))
        self.assertIn("relationMenu.hide();", app_source("stage.js"))
        self.assertTrue(imports("relations.js", "countrydata.js") and imports("relations.js", "terms.js") and imports("main.js", "relations.js") and imports("main.js", "relationmenu.js"))
        self.assertIn("editor.setCountry(colour, patch)", app_source("relations.js"))
        self.assertIn("nearestCapitalColour(model.markers, pixel.x, pixel.y, colour)", app_source("relations.js"))
        self.assertIn('data-role="relation-menu"', (APP / "index.html").read_text(encoding="utf-8"))
        self.assertIn('part("relation-menu")', app_source("main.js"))
        self.assertIn("relationmenu.css", (APP / "index.html").read_text(encoding="utf-8"))
        self.assertIn('data-role="relation-menu"', menu)
        self.assertIn('doc.addEventListener("pointerdown"', app_source("relationmenu.js"))
        self.assertIn("--at-x", app_source("relationmenu.js"))

    def test_a_dropped_map_file_reaches_the_open_action_and_the_browser_is_stopped_from_navigating(self) -> None:
        row = row_starting("`filedrop.js`")
        self.assertIn("`actions.js`", row)
        self.assertTrue(imports("main.js", "filedrop.js"))
        self.assertIn("bindFileDrop({ target: document, onFile: (file) => actions.openFile(file) })", app_source("main.js"))
        self.assertIn("async function openFile(file)", app_source("actions.js"))
        self.assertRegex(app_source("actions.js"), r"\n\s+openFile,\n")
        drop = app_source("filedrop.js")
        for event in ("dragover", "drop"):
            self.assertIn(f'addEventListener("{event}"', drop)
        self.assertEqual(drop.count("event.preventDefault()"), 2, "both events must cancel the browser's own handling")

    def test_the_supervisor_starts_serve_py_and_restarts_it_when_python_code_changes(self) -> None:
        row = row_starting("`System/Tools/appservers/appservers.py`")
        appservers = load_appservers()
        ours = [server for server in appservers.servers() if server["port"] == serve.PORT]
        self.assertEqual([(server["dir"], server["script"]) for server in ours], [(ROOT, ROOT / "serve.py")])
        self.assertIn("`serve.py`", row)
        self.assertIn(".py", appservers.CODE_SUFFIXES)
        self.assertIn("`.py`", row)
        quiet = appservers.SETTLE
        self.assertTrue(appservers.is_stale(started=100.0, newest=200.0, now=200.0 + quiet))
        self.assertFalse(appservers.is_stale(started=300.0, newest=200.0, now=200.0 + quiet))

    def test_the_model_row_matches_name_tags_notices_and_the_water_rule(self) -> None:
        row = row_starting("`model.js`")
        model, markers = app_source("model.js"), app_source("markers.js")
        self.assertIn("`{history, countries}`", row)
        self.assertIn("{ history: true, countries: true }", model)
        for name in ("tagDx", "tagDy"):
            self.assertIn(f"`{name}`", row)
        self.assertIn("marker.tagDx ?? 0", markers)
        self.assertIn('if (!marker.name || marker.type === "label") return null;', markers)
        self.assertIn('if (!name && spec.type === "label")', model)
        self.assertRegex(model, r"function isPaintable\(bits\) \{\s+return \(bits & LAND\) !== 0 && \(bits & WATER\) === 0;")
        self.assertIn("if (!isPaintable(base[i])) continue;", model)
        self.assertIn("!isPaintable(base[y * n + x])", model)
        self.assertRegex(model, r"if \(!\(base\[i\] & WATER\)\) \{\s+writePixel\(")
        self.assertIn("`replace`", row)
        self.assertIn("clearWater(model.planes);", model)

    def test_the_app_names_no_lukeatron_file_so_it_deploys_on_its_own(self) -> None:
        self.assertIn("the app points at none of them", self.section)
        files = [path for suffix in ("*.js", "*.html", "*.css") for path in APP.rglob(suffix)] + [ROOT / "serve.py", ROOT / LAUNCHERS[0]]
        self.assertGreater(len(files), 50, "the file scan found almost nothing, so the scan is broken")
        outward = re.compile(r"System/|ports\.json|catalog\.json|appservers")
        self.assertEqual([path.name for path in files if outward.search(path.read_text(encoding="utf-8"))], [])


class ScreenLayoutRowsTest(unittest.TestCase):
    def test_the_layout_rows_match_the_page_and_the_tool_panel(self) -> None:
        page = (APP / "index.html").read_text(encoding="utf-8")
        for name in ("file-menu", "layerbar", "tool-list", "tool-card"):
            with self.subTest(control=name):
                self.assertIn(f"`{name}`", section_of("controls"))
                self.assertRegex(page, rf'class="{name}[" ]')
        header = page[page.index('<header class="app-header"'):page.index("</header>")]
        self.assertIn('class="layerbar"', header)
        self.assertRegex(header, r'id="file-menu"[^>]*popover')
        self.assertIn('popovertargetaction="hide"', header)
        panel = app_source("toolpanel.js")
        for section in ("brushSection.hidden", "symbolsSection.hidden", "flagsSection.hidden"):
            self.assertIn(section, panel)


class PerformanceRowsTest(unittest.TestCase):
    """The purpose line and the two frame rows of the render guide against the code."""

    def setUp(self) -> None:
        self.frame = row_starting("`render.js` | the browser's frame")
        self.culling = row_starting("`countrylabels.js`, `markers.js` |")
        self.rows = self.frame + self.culling
        self.labels = app_source("countrylabels.js")
        self.render = app_source("render.js")

    def test_there_is_no_separate_performance_section(self) -> None:
        self.assertNotIn("## Performance", ALL_TEXT)
        self.assertNotIn("*Performance*", ALL_TEXT)

    def test_the_purpose_states_the_frame_budget_and_the_row_agrees(self) -> None:
        self.assertIn("A frame costs 16 milliseconds or less", purpose_of())
        for feature in ("scenario", "colony", "country names", "dominion", "enlarged", "eye dropper", "recovery"):
            self.assertIn(feature, ALL_TEXT.lower().replace("eye-dropper", "eye dropper").replace("eyedropper", "eye dropper"))
        for address in (LIVE_URL, CLOUDFLARE_URL, "lukeisham/AltHistoryMap"):
            self.assertIn(address, section_of("app"))
        self.assertIn("run locally with `serve.py`", purpose_of())
        self.assertIn("16 ms or less (60 frames a second)", self.frame)

    def test_the_tests_the_rows_name_exist(self) -> None:
        for name in ("render.test.js", "performance.test.js"):
            self.assertIn(f"`{name}`", self.rows)
            self.assertTrue((ROOT / "tests" / name).exists(), name)

    def test_the_numbers_are_the_code_values(self) -> None:
        samples = js_constant(APP / "countrylabels.js", "SAMPLES_PER_SIDE")
        self.assertIn(f"about {samples} samples a side", self.culling)
        self.assertIn(f"names by {js_constant(APP / 'countrylabels.js', 'CULL_MARGIN')} pixels", self.culling)
        self.assertIn(f"markers by {js_constant(APP / 'markers.js', 'CULL_MARGIN')} pixels", self.culling)
        budget = js_constant(ROOT / "tests/performance.test.js", "FIND_REGIONS_BUDGET_MS")
        self.assertIn(f"`findRegions` takes {budget} ms or less", self.frame)
        settle = js_constant(APP / "render.js", "REGIONS_SETTLE_MS")
        self.assertIn(f"`REGIONS_SETTLE_MS` ({settle} ms)", self.frame)

    def test_a_frame_is_scheduled_once_and_regions_are_found_in_one_place_and_held_during_a_stroke(self) -> None:
        self.assertRegex(self.render, r"function scheduleFrame\(\) \{\s+if \(frameRequest\) return;")
        self.assertEqual(self.render.count("regionSearch("), 1)
        self.assertIn("search ??= regionSearch(", self.render)
        self.assertIn('if (notice.layer === "political") holdRegionsUntilSettled();', self.render)
        self.assertIn("if (staleRegions) return staleRegions;", self.render)
        self.assertNotRegex(self.render, r"function (?:panBy|zoomAt|setView)\([^)]*\) \{[^}]*regions = null")

    def test_a_paint_notice_recolours_only_the_changed_rectangle(self) -> None:
        self.assertIn("dirty = dirty ? unionRect(dirty, notice.rect) : { ...notice.rect };", self.render)
        self.assertIn("layerImage.update(look, makeSource(model, theme), dirty);", self.render)

    def test_a_whole_plane_recolour_and_the_name_search_are_spread_over_frames(self) -> None:
        self.assertIn("layerImage.startRebuild(look, makeSource(model, theme));", self.render)
        self.assertIn("layerImage.stepRebuild(deadline)", self.render)
        self.assertIn("while (!flushLayerImage(Infinity));", self.render)
        budget = js_constant(APP / "render.js", "FRAME_WORK_MS")
        self.assertIn(f"`FRAME_WORK_MS` ({budget} ms)", self.frame)
        rows = js_constant(APP / "layerimage.js", "ROWS_PER_CHECK")
        self.assertIn("`ROWS_PER_CHECK`", self.frame)
        self.assertGreater(int(rows), 0)
        slice_budget = js_constant(ROOT / "tests/performance.test.js", "SEARCH_SLICE_BUDGET_MS")
        self.assertIn(f"no slice of `regionSearch` takes more than {slice_budget} ms", self.frame)
        limit = js_constant(ROOT / "tests/render.test.js", "FRAME_LIMIT_MS")
        self.assertIn(f"when a frame passes {limit} ms", row_starting("`performance.test.js`"))

    def test_startup_overlaps_the_two_fetches_and_yields_between_long_steps(self) -> None:
        row = row_starting("`api.js`, `main.js`")
        main = app_source("main.js")
        for name in ("yieldToBrowser", "loadScenarioBlob", "loadBasemap", "decodeMap", "model.replace"):
            self.assertIn(name, row)
        self.assertLess(main.index("loadScenarioBlob(START_SCENARIO)"), main.index('loadBasemap("data/basemap2.bin")'))
        self.assertIn('loadBasemap("data/basemap.bin")', main)
        self.assertIn("basemap2.bin", row)
        self.assertEqual(main.count("await yieldToBrowser();"), 3)
        self.assertIn("four bytes at a time", row)
        self.assertIn("new Uint32Array(base.buffer, base.byteOffset, wholeWords)", app_source("model.js"))

    def test_names_off_the_stage_and_too_far_out_are_skipped_before_any_text_work(self) -> None:
        self.assertIn("if (nameAlpha <= 0) return;", self.labels)
        self.assertLess(self.labels.index("sx < -CULL_MARGIN"), self.labels.index("widthPerSizeOf(ctx, theme.font, name)"))
        self.assertIn("`widthPerSizeOf`", self.culling)
        self.assertIn(f"at most {js_constant(APP / 'countrylabels.js', 'MAX_CACHED_WIDTHS')} kept", self.culling)


class ReadmeStaysHumanTest(unittest.TestCase):
    def setUp(self) -> None:
        self.text = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_it_is_short(self) -> None:
        self.assertLessEqual(len(self.text.splitlines()), README_MAX_LINES)

    def test_it_holds_no_table_tree_or_developer_heading(self) -> None:
        self.assertNotRegex(self.text, r"(?m)^\|", "a table belongs in the guide")
        self.assertNotIn("```", self.text, "a tree or code block belongs in the guide")
        self.assertNotRegex(self.text, r"(?im)^#+ .*(cross-boundary|navigation|developer|cross-app|decisions)")

    def test_every_path_it_names_exists(self) -> None:
        self.assertEqual([token for token in named_paths(self.text) if not path_exists(token)], [])

    def test_it_points_visitors_at_the_live_site_not_a_download(self) -> None:
        self.assertIn(LIVE_URL, self.text)
        self.assertIn(CLOUDFLARE_URL, self.text)
        self.assertNotRegex(self.text, r"(?i)download the code|download zip|git clone|python3? |serve\.py")

    def test_every_control_it_names_is_on_the_page(self) -> None:
        page = (APP / "index.html").read_text(encoding="utf-8")
        for control in ("Scenarios", "Political", "Province", "Culture", "Edit", "Cities by nation", "Country names", "Save", "Open", "PNG"):
            self.assertIn(f"**{control}**", self.text)
            self.assertIn(control, page, f"the README names {control} but the page has no such control")


if __name__ == "__main__":
    unittest.main()


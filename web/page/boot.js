// Loads Python (Pyodide) and the game, then hands every browser frame to the Python code.
import { loadPyodide } from "./pyodide/pyodide.mjs";
import { Effects } from "./effects.js";

const HOME = "/home/pyodide";
const SAVES = `${HOME}/.amulet_of_granth`;
const SAVE_FILES = ["save.json", "settings.json"];
const PREFIX = "amulet-of-granth/";
const AUTOSAVE_MS = 10_000;
const canvas = document.getElementById("canvas");
const bar = document.getElementById("bar");
const note = document.getElementById("note");
const go = document.getElementById("go");

function show(text, progress) {
  note.textContent = text;
  bar.value = progress;
}

async function bytes(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`${path} did not load (${response.status})`);
  return new Uint8Array(await response.arrayBuffer());
}

function pressed(label) {
  bar.hidden = true;
  go.textContent = label;
  go.hidden = false;
  go.focus();
  return new Promise((resolve) => go.addEventListener("click", resolve, { once: true }));
}

// Saves live in this browser's localStorage. It writes at once, so nothing is lost when a tab
// closes, unlike IndexedDB. The game itself only sees ordinary files.
class Saves {
  constructor(FS) {
    this.FS = FS;
    this.seen = {};
    FS.mkdirTree(SAVES);
    try {
      for (const name of SAVE_FILES) {
        const text = localStorage.getItem(PREFIX + name);
        if (text !== null) FS.writeFile(`${SAVES}/${name}`, text);
        this.seen[name] = this.stamp(name);
      }
      localStorage.setItem(`${PREFIX}test`, "1");
      localStorage.removeItem(`${PREFIX}test`);
      this.work = true;
    } catch (error) {
      this.fail(error);
    }
  }

  stamp(name) {
    const path = `${SAVES}/${name}`;
    if (!this.FS.analyzePath(path).exists) return "gone";
    const { mtime, size, ino } = this.FS.stat(path);
    return `${Number(mtime)}/${size}/${ino}`;
  }

  // Copy every file the game wrote or deleted since the last call.
  store() {
    if (!this.work) return;
    try {
      for (const name of SAVE_FILES) {
        const stamp = this.stamp(name);
        if (stamp === this.seen[name]) continue;
        if (stamp === "gone") localStorage.removeItem(PREFIX + name);
        else localStorage.setItem(
          PREFIX + name, this.FS.readFile(`${SAVES}/${name}`, { encoding: "utf8" }));
        this.seen[name] = stamp;
      }
    } catch (error) {
      this.fail(error);
    }
  }

  fail(error) {
    this.work = false;
    console.warn("This browser keeps no saves:", error);
  }
}

async function load() {
  show("Waking the clock...", 0.05);
  const files = bytes("game.zip");
  const stub = bytes("sdl_stub.wasm");
  const main = bytes("web_main.py");
  const python = await loadPyodide({ env: { HOME } });
  show("Gathering the tools...", 0.4);
  await python.loadPackage(["numpy", "pygame-ce"], { messageCallback() {} });
  python.FS.writeFile("/lib/sdl_stub.so", await stub);
  python.runPython(
    "import ctypes\nctypes.CDLL('/lib/sdl_stub.so', mode=ctypes.RTLD_GLOBAL)");
  await python.loadPackage("tcod", { messageCallback() {} });
  show("Carving the Dungeon...", 0.7);
  python.unpackArchive(await files, "zip", { extractDir: HOME });
  python.FS.writeFile(`${HOME}/web_main.py`, await main);
  const saves = new Saves(python.FS);
  const effects = new Effects(python.FS);
  python.canvas.setCanvas2D(canvas);
  show("Lighting the torches...", 0.9);
  await new Promise((resolve) => setTimeout(resolve));
  const game = python.pyimport("web_main").create_game(
    () => { saves.store(); return new Promise(requestAnimationFrame); }, effects);
  return { game, saves, effects };
}

try {
  const { game, saves, effects } = await load();
  show(saves.work ? "Best with a keyboard and a mouse." :
    "This browser does not keep saves here, so a run lasts until you close the page.", 1);
  // Browsers allow sound only after a click.
  await pressed("Play");
  effects.wake();
  document.body.classList.add("playing");
  canvas.focus();
  canvas.addEventListener("contextmenu", (event) => event.preventDefault());
  // A browser may kill a tab without warning, so the run is also saved while playing.
  const suspend = () => { game.suspend(); saves.store(); };
  const leaving = new AbortController();
  const { signal } = leaving;
  document.addEventListener("visibilitychange", () => document.hidden && suspend(), { signal });
  window.addEventListener("pagehide", suspend, { signal });
  const autosave = setInterval(suspend, AUTOSAVE_MS);
  try {
    await game.run();
  } finally {
    clearInterval(autosave);
    leaving.abort();
    saves.store();
  }
  document.body.classList.remove("playing");
  note.textContent = "The sands have settled.";
  await pressed("Play again");
  location.reload();
} catch (error) {
  console.error(error);
  document.body.classList.remove("playing");
  bar.hidden = go.hidden = true;
  note.textContent = `Something went wrong: ${String(error).trim().split("\n").pop()}`;
}

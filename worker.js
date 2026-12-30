// Exécute generator.py dans le navigateur, sans bloquer l'écran
importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");

const ready = (async () => {
  const py = await loadPyodide();
  const code = await (await fetch("generator.py", { cache: "no-cache" })).text();
  py.runPython(code);
  return py;
})();

onmessage = async ({ data: level }) => {
  const py = await ready;
  postMessage({ level, grid: py.globals.get("new_grid")(level) });
};
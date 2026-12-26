/* Runs in <head>: restores day or night mode, then shows the loading screen once per visit. */
(function () {
  var root = document.documentElement, MIN = 1500, MAX = 5000, start = Date.now(), seen = false;
  try {
    var theme = localStorage.getItem("gf-theme");
    if (theme) root.setAttribute("data-theme", theme);
  } catch (e) {}
  try {
    seen = !!sessionStorage.getItem("gf-seen");
    sessionStorage.setItem("gf-seen", "1");
  } catch (e) {}
  // Links to a section, such as index.html#contact, go straight there.
  if (seen || location.hash) return;

  root.classList.add("loading");
  var done = false;
  function open() {
    if (done) return;
    done = true;
    root.classList.add("opening");
    setTimeout(function () { root.classList.remove("loading", "opening"); }, 750);
  }
  addEventListener("load", function () { setTimeout(open, Math.max(0, MIN - (Date.now() - start))); });
  // A slow photo or font must never keep a visitor waiting.
  setTimeout(open, MAX);
  addEventListener("pointerdown", open, { once: true });
  addEventListener("keydown", open, { once: true });
})();

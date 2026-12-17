/* Global Aviation in Charts: theme switch, split-flap letters and the footer diagonal.
   No libraries. Everything still works with this file blocked: the page shows the final
   letters, the dark theme and a 9 degree footer tag. */

(function () {
    "use strict";
    var root = document.documentElement;

    /* ── Theme: dark by default, remembered when the browser allows it ── */
    function remember(theme) {
        try { localStorage.setItem("gaic-theme", theme); } catch (e) { /* private mode */ }
    }
    var toggle = document.querySelector(".theme-toggle");
    if (toggle) {
        toggle.addEventListener("click", function () {
            var next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
            root.setAttribute("data-theme", next);
            toggle.setAttribute("aria-pressed", next === "light" ? "true" : "false");
            remember(next);
        });
        toggle.setAttribute("aria-pressed", root.getAttribute("data-theme") === "light" ? "true" : "false");
    }

    /* ── Close the chapters menu on Escape or an outside click ── */
    var menu = document.querySelector(".chapters-menu");
    if (menu) {
        document.addEventListener("click", function (e) {
            if (menu.open && !menu.contains(e.target)) menu.open = false;
        });
        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape" && menu.open) { menu.open = false; menu.querySelector("summary").focus(); }
        });
    }

    /* ── Split-flap letters ──
       Each .flaps element holds its final text in its cells already (so it reads correctly
       without this script). Here every cell runs through a few letters before settling,
       left to right, like a departures board. Screen readers get the text from aria-label. */
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    function run(board, delay) {
        var cells = board.querySelectorAll(".cell");
        Array.prototype.forEach.call(cells, function (cell, i) {
            var final = cell.textContent;
            var turns = 4 + Math.floor(Math.random() * 6);
            var step = 0;
            setTimeout(function tick() {
                if (step < turns) {
                    cell.textContent = LETTERS.charAt(Math.floor(Math.random() * LETTERS.length));
                    step += 1;
                    setTimeout(tick, 55);
                } else {
                    cell.textContent = final;
                }
                cell.classList.remove("flip");
                void cell.offsetWidth;  /* restart the flip animation */
                cell.classList.add("flip");
            }, delay + i * 28);
        });
    }
    if (!reduce) {
        var boards = document.querySelectorAll(".flaps[data-flip]");
        if ("IntersectionObserver" in window) {
            var seen = new IntersectionObserver(function (entries) {
                entries.forEach(function (entry) {
                    if (entry.isIntersecting) {
                        run(entry.target, Number(entry.target.getAttribute("data-flip")) || 0);
                        seen.unobserve(entry.target);
                    }
                });
            }, { threshold: 0.4 });
            Array.prototype.forEach.call(boards, function (b) { seen.observe(b); });
        } else {
            Array.prototype.forEach.call(boards, function (b) { run(b, 0); });
        }
    }

    /* ── World Map: shade it with this report's data and keep its theme in step ──
       The map sends "ready" when it has loaded; the page then sends the shading and theme. */
    var maps = document.querySelectorAll("figure.map");
    function mapTheme() { return root.getAttribute("data-theme") === "light" ? "light" : "dark"; }
    Array.prototype.forEach.call(maps, function (fig) {
        var frame = fig.querySelector("iframe");
        var payload;
        try { payload = JSON.parse(fig.getAttribute("data-choropleth")); } catch (e) { return; }
        function send() {
            if (!frame.contentWindow) return;
            var theme = mapTheme();
            var shades = (payload.themes || {})[theme] || {};
            var message = {
                type: "choropleth", values: payload.values, tips: payload.tips,
                title: payload.title, low: payload.low, high: payload.high,
                lo: shades.lo, hi: shades.hi
            };
            frame.contentWindow.postMessage({ type: "setTheme", theme: theme }, "*");
            frame.contentWindow.postMessage(message, "*");
        }
        window.addEventListener("message", function (e) {
            if (e.source === frame.contentWindow && e.data && e.data.type === "ready") send();
        });
        if (toggle) toggle.addEventListener("click", send);
    });

    /* ── Tilt the footer tag to the footer's diagonal ── */
    var footer = document.querySelector("footer");
    if (footer && footer.querySelector(".footer-tag")) {
        var fit = function () {
            var cut = parseFloat(getComputedStyle(footer).getPropertyValue("--ft-cut")) / 100 || 0.39;
            var angle = Math.atan2(footer.offsetHeight, footer.offsetWidth * (1 - cut)) * 180 / Math.PI;
            footer.style.setProperty("--ft-angle", angle.toFixed(2) + "deg");
        };
        fit();
        if ("ResizeObserver" in window) new ResizeObserver(fit).observe(footer);
        else window.addEventListener("resize", fit);
    }
})();

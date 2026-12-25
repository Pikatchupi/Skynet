/* SKYNET Web Studio — galería. Renderiza sites.json sin dependencias. */
(function () {
  "use strict";

  var grid = document.getElementById("gallery");
  var empty = document.getElementById("empty");
  var errorBox = document.getElementById("error");
  var count = document.getElementById("site-count");
  var dateFmt = new Intl.DateTimeFormat("es-ES", { day: "numeric", month: "short", year: "numeric" });

  function fmtDate(iso) {
    if (!iso) return "";
    var d = new Date(iso);
    return isNaN(d.getTime()) ? "" : dateFmt.format(d);
  }

  function buildCard(site) {
    var card = document.createElement("article");
    card.className = "card";

    var link = document.createElement("a");
    link.href = site.url || ("/" + site.slug + "/");

    var shot = document.createElement("div");
    shot.className = "shot";
    if (site.capture) {
      var img = document.createElement("img");
      img.loading = "lazy";
      img.alt = "Captura de " + (site.name || site.slug);
      img.src = site.capture;
      img.addEventListener("error", function () {
        var ph = document.createElement("div");
        ph.className = "shot placeholder";
        ph.textContent = (site.slug || "?").slice(0, 2);
        shot.replaceWith(ph);
      });
      shot.appendChild(img);
    } else {
      shot.classList.add("placeholder");
      shot.textContent = (site.slug || "?").slice(0, 2);
    }

    var meta = document.createElement("div");
    meta.className = "meta";

    var h3 = document.createElement("h3");
    h3.textContent = site.name || site.slug;

    var desc = document.createElement("p");
    desc.className = "desc";
    desc.textContent = site.description || "";

    var foot = document.createElement("div");
    foot.className = "card-foot";

    var dates = document.createElement("p");
    dates.className = "dates";
    var updated = fmtDate(site.updated) || fmtDate(site.created);
    dates.textContent = updated ? "Actualizado: " + updated : (site.slug || "");

    var cta = document.createElement("span");
    cta.className = "cta";
    cta.textContent = "Visitar →";

    foot.appendChild(dates);
    foot.appendChild(cta);
    meta.appendChild(h3);
    if (site.description) meta.appendChild(desc);
    meta.appendChild(foot);

    link.appendChild(shot);
    link.appendChild(meta);
    card.appendChild(link);
    return card;
  }

  function render(sites) {
    grid.textContent = "";
    if (!sites.length) {
      empty.hidden = false;
      count.hidden = true;
      return;
    }
    empty.hidden = true;
    count.hidden = false;
    count.textContent = sites.length + (sites.length === 1 ? " página publicada" : " páginas publicadas");
    var frag = document.createDocumentFragment();
    sites.forEach(function (s) { frag.appendChild(buildCard(s)); });
    grid.appendChild(frag);
  }

  fetch("sites.json", { cache: "no-store" })
    .then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    })
    .then(function (data) {
      var sites = Array.isArray(data) ? data : (data && Array.isArray(data.sites) ? data.sites : null);
      if (!sites) throw new Error("Esquema desconocido");
      sites = sites.filter(function (s) { return s && typeof s === "object" && s.slug; });
      sites.sort(function (a, b) {
        return String(b.updated || b.created || "").localeCompare(String(a.updated || a.created || ""));
      });
      render(sites);
    })
    .catch(function (err) {
      empty.hidden = true;
      count.hidden = true;
      grid.textContent = "";
      errorBox.hidden = false;
      console.error("gallery:", err);
    });
})();
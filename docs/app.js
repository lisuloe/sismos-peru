// Muestra una sección a la vez según el enlace (#inicio, #p1...).
(function () {
  var vistas = Array.prototype.slice.call(document.querySelectorAll(".vista"));
  var pestanas = Array.prototype.slice.call(document.querySelectorAll(".pestanas a"));
  var cabecera = document.querySelector(".cabecera");
  var ids = vistas.map(function (v) { return v.id; });

  function mostrar(id, desplazar) {
    if (ids.indexOf(id) === -1) { id = ids[0]; }
    vistas.forEach(function (v) {
      var activa = v.id === id;
      v.classList.toggle("activa", activa);
      if (activa) {
        // Carga los gráficos interactivos solo cuando se abre la sección
        v.querySelectorAll("iframe[data-src]").forEach(function (f) {
          if (!f.getAttribute("src")) { f.setAttribute("src", f.getAttribute("data-src")); }
        });
      }
    });
    pestanas.forEach(function (a) {
      if (a.getAttribute("data-vista") === id) {
        a.setAttribute("aria-current", "page");
        a.scrollIntoView({ block: "nearest", inline: "nearest" });
      } else {
        a.removeAttribute("aria-current");
      }
    });
    var titulo = document.querySelector("#" + id + " h2");
    document.title = (titulo ? titulo.textContent + " · " : "") + "Sismos en el Perú, 2000–2026";
    // Al cambiar de sección, vuelve al inicio del contenido (justo bajo la cabecera)
    var inicio = cabecera.offsetHeight;
    if (desplazar && window.scrollY > inicio) {
      window.scrollTo({ top: inicio, behavior: "auto" });
    }
  }

  window.addEventListener("hashchange", function () { mostrar(location.hash.slice(1), true); });
  mostrar(location.hash.slice(1), false);
})();

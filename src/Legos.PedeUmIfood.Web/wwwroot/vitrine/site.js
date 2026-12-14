(function () {
  var root = document.getElementById("geo-root");
  if (!root) return;
  var key = "vitrine-bairro";
  var list = document.getElementById("loja-lista");
  function chips() { return Array.prototype.slice.call(document.querySelectorAll("[data-bairro-slug]")); }
  function cards() { return list ? Array.prototype.slice.call(list.querySelectorAll("[data-loja-bairro]")) : []; }
  var original = cards();
  function peso(card) { return parseInt(card.getAttribute("data-ordem"), 10) || 0; }
  function nomeDo(slug) {
    var found = slug;
    chips().forEach(function (chip) { if (chip.getAttribute("data-bairro-slug") === slug) found = chip.getAttribute("data-bairro-nome") || slug; });
    return found;
  }
  function dist(card, lat, lng) {
    var clat = parseFloat(card.getAttribute("data-lat")), clng = parseFloat(card.getAttribute("data-lng"));
    if (isNaN(clat) || isNaN(clng) || lat == null) return 0;
    var dLat = clat - lat, dLng = clng - lng;
    return dLat * dLat + dLng * dLng;
  }
  function apply(slug, lat, lng) {
    cards().sort(function (a, b) {
      var am = a.getAttribute("data-loja-bairro") === slug ? 0 : 1;
      var bm = b.getAttribute("data-loja-bairro") === slug ? 0 : 1;
      if (am !== bm) return am - bm;
      if (am === 0 && lat != null) return dist(a, lat, lng) - dist(b, lat, lng);
      return peso(b) - peso(a);
    }).forEach(function (el) { list.appendChild(el); });
    chips().forEach(function (chip) { chip.classList.toggle("is-on", chip.getAttribute("data-bairro-slug") === slug); });
    var banner = document.getElementById("geo-banner");
    if (banner && slug) {
      banner.hidden = false;
      var nome = banner.querySelector("[data-geo-nome]");
      if (nome) nome.textContent = nomeDo(slug);
    }
  }
  chips().forEach(function (chip) {
    chip.addEventListener("click", function () {
      var slug = chip.getAttribute("data-bairro-slug");
      try { localStorage.setItem(key, slug); } catch (e) {}
      apply(slug, null, null);
    });
  });
  var saved = null;
  try { saved = localStorage.getItem(key); } catch (e) {}
  if (saved) apply(saved, null, null);
  var button = document.getElementById("geo-btn");
  var message = document.getElementById("geo-msg");
  if (button) button.addEventListener("click", function () {
    if (!navigator.geolocation) {
      if (message) message.textContent = "Este navegador não informa a localização. Escolha um bairro.";
      return;
    }
    navigator.geolocation.getCurrentPosition(function (pos) {
      var lat = pos.coords.latitude, lng = pos.coords.longitude, best = null, bestD = Infinity;
      chips().forEach(function (chip) {
        var clat = parseFloat(chip.getAttribute("data-lat")), clng = parseFloat(chip.getAttribute("data-lng"));
        if (isNaN(clat) || isNaN(clng)) return;
        var d = (clat - lat) * (clat - lat) + (clng - lng) * (clng - lng);
        if (d < bestD) { bestD = d; best = chip; }
      });
      if (!best) return;
      var slug = best.getAttribute("data-bairro-slug");
      try { localStorage.setItem(key, slug); } catch (e) {}
      apply(slug, lat, lng);
    }, function () {
      if (message) message.textContent = "Sem localização. Escolha um bairro na lista.";
    }, { enableHighAccuracy: false, maximumAge: 600000, timeout: 8000 });
  });
  var reset = document.getElementById("geo-trocar");
  if (reset) reset.addEventListener("click", function () {
    try { localStorage.removeItem(key); } catch (e) {}
    var banner = document.getElementById("geo-banner");
    if (banner) banner.hidden = true;
    chips().forEach(function (chip) { chip.classList.remove("is-on"); });
    original.forEach(function (el) { list.appendChild(el); });
  });
})();

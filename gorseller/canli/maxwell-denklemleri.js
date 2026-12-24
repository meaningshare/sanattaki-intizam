/* Maxwell denklemleri (kart: yasa.maxwell-denklemleri). Boşlukta ilerleyen elektromanyetik dalga:
 * elektrik alan (E, kırmızı) ve manyetik alan (B, mavi) birbirine ve yayılma yönüne dik, aynı fazda
 * salınır. Frekans değişse de dalga aynı hızla (c = 1/√(μ₀ε₀)) ilerler; yalnız dalga boyu değişir. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.48, 250, 360);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var faz = 0, HIZ = 1.6, LAMBDA = 3.2;          // ekranda ilerleme hızı (birim/s) ve frekans ×1'deki dalga boyu (şematik)
  var f = C.kaydirici(den, {
    etiket: "Frekans", min: 0.5, max: 2, adim: 0.25, deger: 1,
    bicim: function (v) { return "× " + C.sayi(v, 2); }, degisti: function () { ciz(); }
  });
  C.not(kap, "Alan okları birbirine ve yayılma yönüne diktir; boyları ve dalganın ekrandaki hızı şematiktir. Gerçek hız c = 1/√(μ₀ε₀) her frekansta aynıdır.");

  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    // Eğik izdüşüm: x yayılma yönü (yatay), z yukarı (E), y derinlik (B; ekranda sol-aşağı çapraz)
    var L = 6, s = Math.min(W / (L * 1.2), H / 3.4), cx = W * 0.5, cy = H * 0.54;
    function P(x, y, z) { return [cx + s * (x - 0.3 * y), cy - s * (z - 0.42 * y)]; }
    var k = 2 * Math.PI * f.deger() / LAMBDA, A = 0.8;   // dalga sayısı
    function sinyal(x) { return Math.sin(k * x - faz); }
    // yayılma ekseni
    var a = P(-L / 2, 0, 0), b = P(L / 2 + 0.4, 0, 0);
    C.ok(ctx, a[0], a[1], b[0], b[1], R.gri, 1.5);
    C.yazi(ctx, "yayılma yönü", b[0] - 4, b[1] + 18, { boyut: 12, renk: R.soluk, hiza: "right" });
    // alan okları ve zarflar
    var N = 34;
    for (var i = 0; i <= N; i++) {
      var x = -L / 2 + L * i / N, sv = sinyal(x), o = P(x, 0, 0);
      var e = P(x, 0, A * sv), m = P(x, A * sv, 0);
      ctx.strokeStyle = "rgba(192,57,43,0.55)"; ctx.beginPath(); ctx.moveTo(o[0], o[1]); ctx.lineTo(e[0], e[1]); ctx.stroke();
      ctx.strokeStyle = "rgba(37,99,201,0.55)"; ctx.beginPath(); ctx.moveTo(o[0], o[1]); ctx.lineTo(m[0], m[1]); ctx.stroke();
    }
    ctx.lineWidth = 2.5;
    [[R.kirmizi, function (x) { return P(x, 0, A * sinyal(x)); }], [R.mavi, function (x) { return P(x, A * sinyal(x), 0); }]]
      .forEach(function (c) {
        ctx.strokeStyle = c[0]; ctx.beginPath();
        for (var j = 0; j <= 160; j++) { var q = c[1](-L / 2 + L * j / 160); if (j) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }
        ctx.stroke();
      });
    ctx.lineWidth = 1;
    // dalga boyu işareti (iki tepe arası)
    var lam = 2 * Math.PI / k, x0 = (faz + Math.PI / 2) / k;
    while (x0 > -L / 2 + lam) x0 -= lam;
    while (x0 < -L / 2) x0 += lam;
    if (x0 + lam <= L / 2) {
      var u = P(x0, 0, A + 0.25), v = P(x0 + lam, 0, A + 0.25);
      ctx.strokeStyle = R.soluk; ctx.beginPath(); ctx.moveTo(u[0], u[1]); ctx.lineTo(v[0], v[1]); ctx.stroke();
      C.yazi(ctx, "λ", (u[0] + v[0]) / 2, (u[1] + v[1]) / 2 - 6, { boyut: 14, kalin: true, renk: R.soluk, hiza: "center" });
    }
    C.yazi(ctx, "E", 14, H - 30, { boyut: 14, kalin: true, renk: R.kirmizi });
    C.yazi(ctx, "elektrik alan", 30, H - 30, { boyut: 12, renk: R.soluk });
    C.yazi(ctx, "B", 14, H - 12, { boyut: 14, kalin: true, renk: R.mavi });
    C.yazi(ctx, "manyetik alan", 30, H - 12, { boyut: 12, renk: R.soluk });
    C.yazi(ctx, "Değişen E, B'yi; değişen B, E'yi doğurur: dalga kendini taşır", W / 2, 22, { boyut: 15, kalin: true, hiza: "center" });
    okuma.textContent = "Frekans × " + C.sayi(f.deger(), 2) + " → dalga boyu × " + C.sayi(1 / f.deger(), 2) + "; yayılma hızı (c) değişmez.";
  }
  C.dongu(den, kap, function (dt) { faz += dt * HIZ * (2 * Math.PI * f.deger() / LAMBDA); ciz(); });
  t.yenidenCiz = ciz;
})();

window.MaxwellDenklemleri = (function () {
  "use strict";
  var C = window.Canli, R = C.renk;

  function panel(id, ciz, oku) {
    var kap = document.getElementById(id);
    if (!kap) return;
    var t = C.tuval(kap, 0.42, 190, 250);
    var den = C.denetim(kap);
    var okuma = C.okuma(kap);
    var zaman = 0;
    function cizVeOku() {
      ciz(t.ctx, t.W, t.H, zaman);
      okuma.textContent = oku(zaman);
    }
    C.dongu(den, kap, function (dt) {
      zaman += dt;
      cizVeOku();
    });
    t.yenidenCiz = cizVeOku;
  }

  function kondansator() {
    var kap = document.getElementById("maxwell-kondansator");
    if (!kap) return;
    var den = C.denetim(kap);
    var ekle = C.kutucuk(den, "Yer değiştirme akımını ekle (Maxwell)", true, ciz);
    kap.insertAdjacentHTML("beforeend",
      '<svg class="maxwell-kondansator-svg" viewBox="0 0 680 300" role="img" aria-label="Şarj olup boşalan kondansatörde teldeki akım, plakalar arasındaki değişen elektrik alan ve çevrelerindeki manyetik halkalar">' +
      '<defs><marker id="maxwell-kondansator-ok" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="#e24b4a"/></marker></defs>' +
      '<line x1="40" y1="130" x2="300" y2="130" stroke="#888780" stroke-width="4"/>' +
      '<line x1="380" y1="130" x2="640" y2="130" stroke="#888780" stroke-width="4"/>' +
      '<ellipse data-loop="sol" cx="150" cy="130" rx="12" ry="48" fill="none" stroke="#378add" stroke-width="4"/>' +
      '<ellipse data-loop="orta" cx="340" cy="130" rx="12" ry="48" fill="none" stroke="#378add" stroke-width="4"/>' +
      '<ellipse data-loop="sag" cx="530" cy="130" rx="12" ry="48" fill="none" stroke="#378add" stroke-width="4"/>' +
      '<g data-yukler></g><g data-e-alani></g>' +
      '<line x1="300" y1="70" x2="300" y2="190" stroke="#444441" stroke-width="7"/>' +
      '<line x1="380" y1="70" x2="380" y2="190" stroke="#444441" stroke-width="7"/>' +
      '<text data-sol-yuk x="290" y="64" style="fill:#1d9e75;font-size:20px">+</text>' +
      '<text data-sag-yuk x="390" y="64" style="fill:#1d9e75;font-size:20px">−</text>' +
      '<text x="150" y="250">Teldeki akım</text><text x="340" y="250">Plakalar arası</text>' +
      '<text x="530" y="250">Teldeki akım</text>' +
      '<text data-kondansator-okuma x="340" y="275" aria-live="polite"></text></svg>' +
      '<p class="maxwell-ekleme-not">Kırmızı oklar: elektrik alan · Yeşil noktalar: yükler · Mavi halkalar: manyetik alan</p>');
    var svg = kap.querySelector("svg");
    var yukler = svg.querySelector("[data-yukler]");
    var eAlani = svg.querySelector("[data-e-alani]");
    var halkalar = [
      svg.querySelector('[data-loop="sol"]'),
      svg.querySelector('[data-loop="orta"]'),
      svg.querySelector('[data-loop="sag"]')
    ];
    var solYuk = svg.querySelector("[data-sol-yuk]");
    var sagYuk = svg.querySelector("[data-sag-yuk]");
    var okuma = svg.querySelector("[data-kondansator-okuma]");
    var yukNoktalar = [];
    [40, 380].forEach(function (baslangic) {
      for (var k = 0; k < 5; k++) {
        var daire = document.createElementNS("http://www.w3.org/2000/svg", "circle");
        daire.setAttribute("cy", "130");
        daire.setAttribute("r", "6");
        daire.setAttribute("fill", "#1d9e75");
        daire.setAttribute("opacity", ".9");
        yukler.appendChild(daire);
        yukNoktalar.push({ baslangic: baslangic, sira: k, dugum: daire });
      }
    });
    var alanCizgileri = [];
    for (var i = 0; i < 6; i++) {
      var cizgi = document.createElementNS("http://www.w3.org/2000/svg", "line");
      cizgi.setAttribute("y1", 85 + i * 18);
      cizgi.setAttribute("y2", 85 + i * 18);
      cizgi.setAttribute("stroke", "#e24b4a");
      cizgi.setAttribute("stroke-width", "3");
      cizgi.setAttribute("marker-end", "url(#maxwell-kondansator-ok)");
      eAlani.appendChild(cizgi);
      alanCizgileri.push(cizgi);
    }
    var zaman = 0;

    function ciz() {
      var akim = Math.cos(zaman);
      var yuk = Math.sin(zaman);
      var parlaklik = Math.abs(akim).toFixed(2);
      halkalar[0].setAttribute("opacity", parlaklik);
      halkalar[2].setAttribute("opacity", parlaklik);
      halkalar[1].setAttribute("opacity", ekle.deger() ? parlaklik : "0");
      solYuk.textContent = yuk >= 0 ? "+" : "−";
      sagYuk.textContent = yuk >= 0 ? "−" : "+";

      yukNoktalar.forEach(function (nokta) {
        var x = ((nokta.sira * 52 + zaman * 90 * akim) % 260 + 260) % 260;
        nokta.dugum.setAttribute("cx", nokta.baslangic + x);
      });

      alanCizgileri.forEach(function (cizgi) {
        var uzunluk = 70 * yuk;
        cizgi.setAttribute("x1", 340 - uzunluk / 2);
        cizgi.setAttribute("x2", 340 + uzunluk / 2);
        cizgi.setAttribute("marker-end", Math.abs(uzunluk) > 6 ? "url(#maxwell-kondansator-ok)" : "none");
      });

      okuma.textContent = ekle.deger()
        ? "Değişen E alanı da manyetik alan oluşturur: halkalar her yerde var"
        : "Plakalar arasında yük geçmez: eski yasaya göre manyetik alan yok";
    }

    C.dongu(den, kap, function (dt) {
      zaman += dt * 2;
      ciz();
    });
  }

  function baslat() {
    panel("maxwell-gauss-elektrik", function (ctx, W, H, zaman) {
      C.temizle({ ctx: ctx, W: W, H: H });
      var cx = W / 2, cy = H / 2, r = Math.min(W, H) * 0.28;
      ctx.strokeStyle = R.cizgi; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(cx, cy, r * 0.52, 0, 2 * Math.PI); ctx.stroke();
      for (var i = 0; i < 12; i++) {
        var a = i * 2 * Math.PI / 12;
        var x1 = cx + Math.cos(a) * 15, y1 = cy + Math.sin(a) * 15;
        var x2 = cx + Math.cos(a) * r, y2 = cy + Math.sin(a) * r;
        C.ok(ctx, x1, y1, x2, y2, R.kirmizi, 1.5);
        var u = (zaman * 0.35 + i / 12) % 1;
        ctx.fillStyle = R.turuncu;
        ctx.beginPath(); ctx.arc(x1 + (x2 - x1) * u, y1 + (y2 - y1) * u, 3, 0, 2 * Math.PI); ctx.fill();
      }
      ctx.fillStyle = R.kirmizi; ctx.beginPath(); ctx.arc(cx, cy, 13, 0, 2 * Math.PI); ctx.fill();
      C.yazi(ctx, "+", cx, cy + 5, { boyut: 17, kalin: true, renk: "#fff", hiza: "center" });
      C.yazi(ctx, "pozitif yük", cx, cy + r + 22, { boyut: 12, renk: R.soluk, hiza: "center" });
    }, function () { return "Yükten dışarı yönelen E alanı · Akı yükle artar."; });

    panel("maxwell-gauss-manyetik", function (ctx, W, H, zaman) {
      C.temizle({ ctx: ctx, W: W, H: H });
      var cx = W / 2, top = H * 0.37, bottom = H * 0.63;
      var widths = [W * 0.22, W * 0.34, W * 0.45];
      widths.forEach(function (rx, index) {
        var ry = H * (0.28 + index * 0.035);
        [-1, 1].forEach(function (side) {
          function nokta(u) {
            if (u < 0.78) {
              var q = u / 0.78, v = 1 - q;
              var x = v * v * v * cx
                + 3 * v * v * q * (cx + side * rx)
                + 3 * v * q * q * (cx + side * rx)
                + q * q * q * cx;
              var y = v * v * v * top
                + 3 * v * v * q * (top - ry * 0.2)
                + 3 * v * q * q * (bottom + ry * 0.2)
                + q * q * q * bottom;
              return [x, y];
            }
            var ic = (u - 0.78) / 0.22;
            return [cx, bottom - (bottom - top) * ic];
          }
          var u = (zaman * 0.22 + index * 0.17) % 1;
          var p = nokta(u);
          ctx.fillStyle = R.mavi;
          ctx.beginPath(); ctx.arc(p[0], p[1], 3, 0, 2 * Math.PI); ctx.fill();
          ctx.strokeStyle = "rgba(37,99,201,0.42)"; ctx.lineWidth = 1.3;
          ctx.beginPath();
          var start = nokta(0);
          ctx.moveTo(start[0], start[1]);
          ctx.bezierCurveTo(cx + side * rx, top - ry * 0.2,
            cx + side * rx, bottom + ry * 0.2, cx, bottom);
          ctx.lineTo(cx, top);
          ctx.stroke();
          if (side === 1) {
            var p1 = nokta(0.47), p2 = nokta(0.50);
            C.ok(ctx, p1[0], p1[1], p2[0], p2[1], R.mavi, 1.2);
          }
        });
      });
      ctx.fillStyle = R.kirmizi; ctx.fillRect(cx - 18, top, 36, bottom - top);
      ctx.fillStyle = "#fff"; ctx.font = "600 12px system-ui"; ctx.textAlign = "center";
      ctx.fillText("N", cx, top + 18);
      ctx.fillStyle = "#fff"; ctx.fillText("S", cx, bottom - 5);
      C.yazi(ctx, "Alan çizgileri mıknatıs dışında N → S", cx, H - 8,
        { boyut: 11, renk: R.soluk, hiza: "center" });
    }, function () { return "B alanı kapalı döngüler oluşturur; tekil manyetik kutup yoktur."; });

    panel("maxwell-faraday", function (ctx, W, H, zaman) {
      C.temizle({ ctx: ctx, W: W, H: H });
      var cx = W / 2, cy = H * 0.48, r = Math.min(W, H) * 0.3;
      var fazB = zaman * 1.35, b = Math.sin(fazB), db = Math.cos(fazB);
      var yonE = db >= 0 ? -1 : 1;
      var bRenk = b >= 0 ? R.mavi : R.turuncu;

      ctx.fillStyle = b >= 0 ? "rgba(37,99,201,0.10)" : "rgba(194,120,3,0.10)";
      ctx.beginPath(); ctx.arc(cx, cy, r * (0.32 + Math.abs(b) * 0.12), 0, 2 * Math.PI); ctx.fill();
      for (var i = 0; i < 12; i++) {
        var aB = i * Math.PI / 6;
        var rr = r * (0.16 + (i % 3) * 0.1);
        var bx = cx + Math.cos(aB) * rr, by = cy + Math.sin(aB) * rr;
        ctx.fillStyle = bRenk;
        ctx.beginPath(); ctx.arc(bx, by, 4, 0, 2 * Math.PI); ctx.fill();
        ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.5;
        ctx.beginPath();
        if (b >= 0) {
          ctx.moveTo(bx - 2, by); ctx.lineTo(bx + 2, by);
          ctx.moveTo(bx, by - 2); ctx.lineTo(bx, by + 2);
        } else {
          ctx.moveTo(bx - 2, by - 2); ctx.lineTo(bx + 2, by + 2);
          ctx.moveTo(bx + 2, by - 2); ctx.lineTo(bx - 2, by + 2);
        }
        ctx.stroke();
      }

      ctx.strokeStyle = R.kirmizi; ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, 2 * Math.PI); ctx.stroke();
      for (var j = 0; j < 4; j++) {
        var aE = zaman * 0.9 * yonE + j * Math.PI / 2;
        var xE = cx + Math.cos(aE) * r, yE = cy + Math.sin(aE) * r;
        var tx = -Math.sin(aE) * yonE, ty = Math.cos(aE) * yonE;
        C.ok(ctx, xE - tx * 9, yE - ty * 9, xE + tx * 2, yE + ty * 2, R.kirmizi, 1.8);
      }
      C.yazi(ctx, b >= 0 ? "B dışarı ⊙" : "B içeri ⊗", cx, cy + 5,
        { boyut: 13, kalin: true, renk: bRenk, hiza: "center" });
      C.yazi(ctx, "değişen B akısı", cx, cy - r * 0.55,
        { boyut: 11, renk: R.soluk, hiza: "center" });
      C.yazi(ctx, "E alanı kapalı çizgide dolaşır", cx, H - 8,
        { boyut: 11, renk: R.kirmizi, hiza: "center" });
    }, function (zaman) {
      var db = Math.cos(zaman * 1.35);
      return (db >= 0 ? "B akısı artıyor" : "B akısı azalıyor")
        + " · İndüklenen E’nin dolaşım yönü buna göre tersine döner.";
    });

    panel("maxwell-ampere", function (ctx, W, H, zaman) {
      C.temizle({ ctx: ctx, W: W, H: H });
      var cy = H * 0.45, r = Math.min(W * 0.18, H * 0.25);
      var merkezler = [
        { x: W * 0.27, baslik: "İletim akımı J", tip: "akim" },
        { x: W * 0.73, baslik: "Değişen E alanı", tip: "yer" }
      ];
      merkezler.forEach(function (kaynak) {
        var cx = kaynak.x;
        var yonB = kaynak.tip === "akim" || Math.cos(zaman * 1.25) >= 0 ? 1 : -1;
        for (var i = 0; i < 3; i++) {
          var rx = r * (0.55 + i * 0.35), ry = rx * 0.55;
          ctx.strokeStyle = "rgba(37,99,201," + (0.4 + i * 0.12) + ")";
          ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, 0, 0, 2 * Math.PI); ctx.stroke();
          var a = yonB * (zaman * 0.9 + i * 1.9);
          var ax = cx + rx * Math.cos(a), ay = cy + ry * Math.sin(a);
          var tx = yonB * -rx * Math.sin(a), ty = yonB * ry * Math.cos(a);
          var len = Math.hypot(tx, ty) || 1;
          C.ok(ctx, ax - tx / len * 8, ay - ty / len * 8,
            ax + tx / len * 2, ay + ty / len * 2, R.mavi, 1.7);
        }
        if (kaynak.tip === "akim") {
          ctx.strokeStyle = R.turuncu; ctx.lineWidth = 4;
          ctx.beginPath(); ctx.moveTo(cx, cy - 31); ctx.lineTo(cx, cy + 31); ctx.stroke();
          [0, 1, 2].forEach(function (n) {
            var py = cy + ((zaman * 45 + n * 24) % 58) - 29;
            C.ok(ctx, cx, py + 7, cx, py - 7, R.turuncu, 1.6);
          });
        } else {
          var e = Math.sin(zaman * 1.25);
          ctx.strokeStyle = R.cizgi; ctx.lineWidth = 4;
          ctx.beginPath(); ctx.moveTo(cx - 24, cy - 29); ctx.lineTo(cx + 24, cy - 29); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(cx - 24, cy + 29); ctx.lineTo(cx + 24, cy + 29); ctx.stroke();
          for (var j = 0; j < 3; j++) {
            var ex = cx + (j - 1) * 12;
            C.ok(ctx, ex, cy + (e >= 0 ? 17 : -17), ex, cy + (e >= 0 ? -17 : 17), R.kirmizi, 1.5);
          }
        }
        C.yazi(ctx, kaynak.baslik, cx, H - 15,
          { boyut: 11, kalin: true, renk: kaynak.tip === "akim" ? R.turuncu : R.kirmizi, hiza: "center" });
      });
      C.yazi(ctx, "Her iki kaynak çevresinde dolaşan B", W / 2, 15,
        { boyut: 11, kalin: true, renk: R.mavi, hiza: "center" });
    }, function (zaman) {
      return Math.cos(zaman * 1.25) >= 0
        ? "Akım J ve artan E, çevrelerinde aynı yönde dolaşan B alanı oluşturur."
        : "Akım J ile azalan E de çevrelerinde B alanı oluşturur; E katkısının yönü değişir.";
    });
    kondansator();
  }
  return { baslat: baslat };
})();

/* Kablosuz haberleşme: doğrudan ve duvardan yansıyan dalga yolları. */
(function () {
  "use strict";
  var C = window.Canli;
  var kap = document.getElementById("canli-kullanim");
  if (!kap) return;
  var den = C.denetim(kap);
  var faz = 0;
  var yaricap = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches ? 300 : 0;
  var aciklama = [
    "Antendeki değişken akım dalgayı başlatır.",
    "E ve B alanları birbirini doğurarak ilerler.",
    "Yüzeyden yansıyan dalga oluşur.",
    "Doğrudan ve yansıyan dalga alıcıya farklı zamanlarda ulaşır."
  ];
  kap.insertAdjacentHTML("beforeend",
    '<div class="wireless-sahne"><svg viewBox="0 0 680 330" role="img" aria-label="Dalga modem anteninden yayılır, yüzeyden yansır ve telefon ya da bilgisayar antenine iki yoldan ulaşır">' +
    '<defs><clipPath id="maxwell-wireless-ust"><rect width="680" height="200"/></clipPath></defs>' +
    '<g clip-path="url(#maxwell-wireless-ust)">' +
    '<circle data-dalga="direkt" cx="80" cy="80" fill="none" stroke="#7f77dd" stroke-width="3"/>' +
    '<circle data-dalga="yansiyan" cx="80" cy="320" fill="none" stroke="#d85a30" stroke-width="3" stroke-dasharray="7 5"/>' +
    '</g><g data-alan="E" clip-path="url(#maxwell-wireless-ust)"></g>' +
    '<g data-alan="B" clip-path="url(#maxwell-wireless-ust)"></g>' +
    '<rect x="40" y="200" width="600" height="10" fill="#878787"/>' +
    '<text x="340" y="228">Dalganın yoluna çıkan yüzey</text><circle cx="80" cy="80" r="10" fill="#1e8449"/>' +
    '<text x="80" y="55">Modem anteni</text><circle data-alici cx="600" cy="80" r="10" fill="#1e8449"/>' +
    '<text x="600" y="55">Telefon/PC anteni</text></svg></div>' +
    '<div class="wireless-lejant" aria-label="Alan çizgilerinin açıklaması">' +
    '<span class="wireless-e">Kırmızı çizgiler: E · Elektrik alan</span><span class="wireless-b">Mavi çizgiler: B · Manyetik alan</span></div>' +
    '<div class="wireless-adimlar" aria-label="Kablosuz iletişim aşamaları">' +
    '<div class="wireless-adim"><b>1. Üretim</b><span>Ampère–Maxwell</span></div>' +
    '<div class="wireless-adim"><b>2. Yayılım</b><span>Faraday + Ampère</span></div>' +
    '<div class="wireless-adim"><b>3. Yansıma</b><span>Sınır koşulları</span></div>' +
    '<div class="wireless-adim"><b>4. Alım</b><span>Faraday</span></div>' +
    '</div><p class="wireless-mesaj" aria-live="polite"></p>' +
    '<p class="wireless-aciklama">Modem antenindeki salınan akım elektromanyetik dalga oluşturur. Bu dalgada değişen elektrik ve manyetik alanlar birbirini doğurarak ilerler. Dalganın bir kısmı telefona ya da bilgisayara doğrudan ulaşır. Yolundaki bir yüzeye çarpan kısmı ise oradaki elektronları salındırır ve yansıyan dalgayı oluşturur; kalan enerji soğurulur veya yüzeyden geçer. Alıcıya farklı yollardan gelen dalgalar üst üste binerek sinyali güçlendirebilir ya da zayıflatabilir.</p>' +
    '<p class="wireless-sonuc"><strong>Maxwell denklemleri</strong>, kablosuz sinyalin antende nasıl doğduğunu, boşlukta nasıl ilerlediğini, yüzeylerden nasıl yansıdığını ve alıcıda nasıl tekrar elektrik sinyaline dönüştüğünü açıklar.</p>');
  var direkt = kap.querySelector('[data-dalga="direkt"]');
  var yansiyan = kap.querySelector('[data-dalga="yansiyan"]');
  var alanE = kap.querySelector('[data-alan="E"]');
  var alanB = kap.querySelector('[data-alan="B"]');
  var alici = kap.querySelector("[data-alici]");
  var adimlar = kap.querySelectorAll(".wireless-adim");
  var mesaj = kap.querySelector(".wireless-mesaj");

  function cizAlan(katman, renk, eksen) {
    while (katman.firstChild) katman.removeChild(katman.firstChild);
    for (var x = 100; x <= 590 && x - 80 <= yaricap; x += 16) {
      var a = Math.sin((x - 80) * Math.PI / 60 - faz);
      var cizgi = document.createElementNS("http://www.w3.org/2000/svg", "line");
      cizgi.setAttribute("x1", x);
      cizgi.setAttribute("y1", 80);
      cizgi.setAttribute("x2", eksen === "E" ? x : x - 22 * a);
      cizgi.setAttribute("y2", eksen === "E" ? 80 - 40 * a : 80 + 28 * a);
      cizgi.setAttribute("stroke", renk);
      cizgi.setAttribute("stroke-width", "3");
      katman.appendChild(cizgi);
    }
  }

  function ciz() {
    cizAlan(alanE, "#e24b4a", "E");
    cizAlan(alanB, "#378add", "B");
    direkt.setAttribute("r", yaricap);
    yansiyan.setAttribute("r", yaricap);
    var asama = yaricap < 50 ? 0 : yaricap < 120 ? 1 : yaricap < 520 ? 2 : 3;
    adimlar.forEach(function (adim, i) {
      adim.classList.toggle("aktif", i === asama);
    });
    var aliciVurusu = (yaricap >= 520 && yaricap < 545) || (yaricap >= 573 && yaricap < 598);
    alici.setAttribute("r", aliciVurusu ? 17 : 10);
    mesaj.textContent = aciklama[asama];
  }

  C.dongu(den, kap, function (dt) {
    yaricap = (yaricap + dt * 70) % 640;
    faz += dt * 4;
    ciz();
  });
})();
/* Radar: elektromanyetik yankının gidiş-dönüş süresinden mesafe ölçümü. */
(function () {
  "use strict";

  function baslat() {
    var kap = document.getElementById("maxwell-radar");
    if (!kap) return false;
    var C = window.Canli;
    if (!C) {
      kap.textContent = "Animasyon yüklenemedi: Canli yardımcı dosyası bulunamadı.";
      return true;
    }

    var den = C.denetim(kap);
    den.classList.add("radar-kontroller");
    var mesafe = 5, zaman = 0;
    var dalgaAcik = true, eAcik = true, bAcik = true;
    var radarX = 92, radarY = 278, paketUzunlugu = 92, donguSuresi = 4.6;
    kap.insertAdjacentHTML("beforeend",
      '<div class="radar-sahne"><svg viewBox="0 0 680 360" role="img" aria-label="Radar elektromanyetik dalgayı gönderir, cisimden dönen yankıyı alır ve ekranda gösterir">' +
      '<defs><linearGradient id="maxwell-radar-gok" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dfe9f7"/><stop offset="1" stop-color="#f6f9ff"/></linearGradient></defs>' +
      '<rect width="680" height="360" fill="url(#maxwell-radar-gok)"/><rect y="300" width="680" height="60" fill="#b9c2a8"/>' +
      '<line data-yol x1="92" y1="278" x2="450" y2="130" stroke="#8b8b85" stroke-width="1.5" stroke-dasharray="5 6"/>' +
      '<g><rect x="64" y="278" width="52" height="22" rx="3" fill="#6b7280"/><path d="M75 278 Q91 253 105 278 Z" fill="#9ca3af" stroke="#4b5563" stroke-width="2"/></g>' +
      '<text x="90" y="328" text-anchor="middle" fill="#1d2430">Radar</text>' +
      '<g data-hedef><circle r="18" fill="#858b96" stroke="#444" stroke-width="2"/><circle r="5" fill="#d9d5c9"/></g>' +
      '<text data-hedef-etiket y="164" text-anchor="middle" fill="#1d2430">Cisim</text>' +
      '<g data-dalga-giden></g><g data-dalga-donen></g>' +
      '<g data-radar-ekran transform="translate(476 14)">' +
      '<rect width="190" height="84" rx="8" fill="#fffefb" stroke="#d9d5c9"/>' +
      '<text x="10" y="18" font-size="11" fill="#5a6270">Radar ekranı</text>' +
      '<text x="180" y="76" text-anchor="end" font-size="10" fill="#5a6270">uzak →</text>' +
      '<path data-ekran-iz fill="none" stroke="#1d9e75" stroke-width="2"/></g>' +
      '<text data-asama x="340" y="30" text-anchor="middle" font-weight="600" fill="#1d2430"></text></svg></div>' +
      '<p class="radar-okuma" data-radar-okuma aria-live="polite"></p>' +
      '<div class="radar-alan-lejant"><span class="radar-e">Kırmızı: E · Elektrik alan</span><span class="radar-b">Mavi: B · Manyetik alan</span></div>');

    var svg = kap.querySelector("svg");
    var yol = svg.querySelector("[data-yol]");
    var hedef = svg.querySelector("[data-hedef]");
    var hedefEtiket = svg.querySelector("[data-hedef-etiket]");
    var giden = svg.querySelector("[data-dalga-giden]");
    var donen = svg.querySelector("[data-dalga-donen]");
    var asamaYazisi = svg.querySelector("[data-asama]");
    var okuma = kap.querySelector("[data-radar-okuma]");
    var ekranIz = svg.querySelector("[data-ekran-iz]");
    function dalgaParcasi(baslangic, bitis, yon, faz) {
      if (!dalgaAcik || bitis - baslangic < 2) return "";
      var d = { x: 330 + mesafe * 24 - radarX, y: 130 - radarY };
      var uzunluk = Math.hypot(d.x, d.y);
      d.x /= uzunluk;
      d.y /= uzunluk;
      var p = { x: -d.y, y: d.x };
      var eYolu = "", bNoktalari = "";
      var adim = Math.max(4, Math.floor((bitis - baslangic) / 35));
      for (var s = baslangic; s <= bitis; s += adim) {
        var u = (s - baslangic) / (bitis - baslangic);
        var zarf = Math.sin(Math.PI * u);
        var salinim = Math.sin(s * .17 - yon * faz * 10) * 20 * zarf;
        var x = radarX + d.x * s, y = radarY + d.y * s;
        var ex = x + p.x * salinim, ey = y + p.y * salinim;
        eYolu += (eYolu ? "L" : "M") + ex.toFixed(1) + " " + ey.toFixed(1);
        if (Math.round((s - baslangic) / adim) % 4 === 0) {
          bNoktalari += '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1)
            + '" r="2.7" fill="#378add"/>';
        }
      }
      var html = "";
      if (eAcik) html += '<path d="' + eYolu + '" fill="none" stroke="#e24b4a" stroke-width="2.5"/>';
      if (bAcik) html += bNoktalari;
      return html;
    }

    function ciz() {
      var x0 = radarX, y0 = radarY;
      var x1 = 330 + mesafe * 24, y1 = 130;
      var dx = x1 - x0, dy = y1 - y0;
      var uzaklikPiksel = Math.hypot(dx, dy);
      var zamanDongu = zaman % donguSuresi;
      var ilerleme = zamanDongu < donguSuresi / 2
        ? zamanDongu / (donguSuresi / 2) * uzaklikPiksel
        : (1 - (zamanDongu - donguSuresi / 2) / (donguSuresi / 2)) * uzaklikPiksel;
      var donus = zamanDongu >= donguSuresi / 2;
      var baslangic = Math.max(0, ilerleme - paketUzunlugu);
      var bitis = Math.min(uzaklikPiksel, ilerleme + (donus ? paketUzunlugu : 0));
      var echoX = 34 + mesafe / 10 * 168;
      var taramaX = 34 + zamanDongu / donguSuresi * 168;
      var ekranYolu = "";

      yol.setAttribute("x2", x1);
      hedef.setAttribute("transform", "translate(" + x1 + " " + y1 + ")");
      hedefEtiket.setAttribute("x", x1);
      var paket = dalgaParcasi(baslangic, bitis, donus ? -1 : 1, zamanDongu);
      if (donus) {
        donen.innerHTML = paket;
        giden.innerHTML = "";
      } else {
        giden.innerHTML = paket;
        donen.innerHTML = "";
      }

      asamaYazisi.textContent = donus ? "Yankı radara geri dönüyor" : "Radar dalgası cisme ilerliyor";
      for (var sx = 8; sx <= 180; sx += 2) {
        var y = 55 + Math.sin(sx * 1.3 + zaman * 9) * .8;
        var fark = sx - echoX;
        if (Math.abs(fark) < 9 && Math.abs(taramaX - echoX) < 22) {
          y -= 28 * (1 - Math.abs(fark) / 9) * (1 - Math.abs(taramaX - echoX) / 22);
        }
        ekranYolu += (sx === 8 ? "M" : "L") + sx + " " + y.toFixed(1);
      }
      ekranIz.setAttribute("d", ekranYolu);
      okuma.textContent = "Uzaklık: " + mesafe + " km · Gidiş-dönüş süresi: 2d/c ≈ "
        + (2 * mesafe / 299792 * 1000000).toFixed(1) + " µs";
    }

    C.kutucuk(den, "Dalga", true, function (v) { dalgaAcik = v; ciz(); });
    C.kutucuk(den, "E (kırmızı)", true, function (v) { eAcik = v; ciz(); });
    C.kutucuk(den, "B (mavi)", true, function (v) { bAcik = v; ciz(); });
    C.kaydirici(den, {
      etiket: "Uzaklık",
      min: 1,
      max: 10,
      adim: 1,
      deger: mesafe,
      bicim: function (v) { return v + " km"; },
      degisti: function (v) { mesafe = v; ciz(); }
    });

    ciz();
    C.dongu(den, kap, function (dt) {
      zaman += dt;
      ciz();
    });
    return true;
  }

  // Script sayfa yüklenmeden çalışırsa kapsayıcıyı bekle.
  if (!baslat()) document.addEventListener("DOMContentLoaded", baslat);
})();

/* Optik: Fresnel yansıması ve Snell kırılması için şematik p-polarize ışık. */
(function () {
  "use strict";
  var C = window.Canli;
  var kap = document.getElementById("maxwell-optik");
  if (!kap) return;
  var den = C.denetim(kap);
  den.classList.add("optik-kontroller");
  den.insertAdjacentHTML("beforeend",
    '<label><input type="checkbox" data-dalga checked> Dalga</label>' +
    '<label><input type="checkbox" data-e checked> E <span>(kırmızı)</span></label>' +
    '<label><input type="checkbox" data-b checked> B <span>(mavi)</span></label>' +
    '<label for="maxwell-optik-aci">Açı</label>' +
    '<input id="maxwell-optik-aci" data-aci type="range" min="0" max="75" value="40">' +
    '<output data-aci-deger>40°</output>');
  var ters = false;
  kap.insertAdjacentHTML("beforeend",
    '<div class="optik-sahne"><svg viewBox="0 0 680 400" role="img" aria-label="Işığın hava ve cam sınırında yansıması ve kırılması">' +
    '<rect data-cam x="40" y="200" width="600" height="180" fill="#378add" opacity=".12"/>' +
    '<line x1="40" y1="200" x2="640" y2="200" stroke="#888780" stroke-width="2"/>' +
    '<line x1="340" y1="30" x2="340" y2="370" stroke="#888780" stroke-dasharray="4 4"/>' +
    '<text data-ust x="50" y="40">Hava</text><text data-alt x="50" y="370">Cam</text>' +
    '<text x="630" y="40" text-anchor="end">Mor: gelen · Turuncu: yansıyan · Yeşil: kırılan</text>' +
    '<g data-isik></g></svg></div>' +
    '<p class="optik-okuma" aria-live="polite"></p>');
  var yonDugmesi = C.dugme(den, "Yönü değiştir", function () {
    ters = !ters;
    ciz();
  });
  yonDugmesi.setAttribute("aria-label", "Işığın geldiği ortamı değiştir");
  var svg = kap.querySelector("svg");
  var isik = kap.querySelector("[data-isik]");
  var cam = kap.querySelector("[data-cam]");
  var ustEtiket = kap.querySelector("[data-ust]");
  var altEtiket = kap.querySelector("[data-alt]");
  var aci = kap.querySelector("[data-aci]");
  var aciDeger = kap.querySelector("[data-aci-deger]");
  var dalga = kap.querySelector("[data-dalga]");
  var eKutusu = kap.querySelector("[data-e]");
  var bKutusu = kap.querySelector("[data-b]");
  var okuma = kap.querySelector(".optik-okuma");
  var zaman = 0;

  function isin(dx, dy, from, len, n, genlik, renk) {
    var e = [], b = [], oklar = [];
    for (var u = from, i = 0; u <= from + len; u += 3, i++) {
      var salinim = Math.sin(u * n * Math.PI / 32 - zaman);
      var x = 340 + dx * u, y = 200 + dy * u;
      var ex = x - dy * salinim * genlik, ey = y + dx * salinim * genlik;
      var bx = x - salinim * genlik * 0.6, by = y + salinim * genlik * 0.45;
      e.push((i ? "L" : "M") + ex.toFixed(1) + " " + ey.toFixed(1));
      b.push((i ? "L" : "M") + bx.toFixed(1) + " " + by.toFixed(1));
      if (i % 4 === 2) {
        oklar.push('<line x1="' + x.toFixed(1) + '" y1="' + y.toFixed(1) +
          '" x2="' + ex.toFixed(1) + '" y2="' + ey.toFixed(1) +
          '" stroke="#e24b4a" stroke-width="2.5"/>');
        oklar.push('<line x1="' + x.toFixed(1) + '" y1="' + y.toFixed(1) +
          '" x2="' + bx.toFixed(1) + '" y2="' + by.toFixed(1) +
          '" stroke="#378add" stroke-width="2.5"/>');
      }
    }
    var eksen = '<line x1="' + (340 + dx * from).toFixed(1) + '" y1="' + (200 + dy * from).toFixed(1) +
      '" x2="' + (340 + dx * (from + len)).toFixed(1) + '" y2="' + (200 + dy * (from + len)).toFixed(1) +
      '" stroke="' + renk + '" stroke-width="2.5"/>';
    var dalgalar = "";
    if (dalga.checked) {
      dalgalar += '<path d="' + e.join(" ") + '" fill="none" stroke="#e24b4a" stroke-width="2"/>';
      if (bKutusu.checked) {
        dalgalar += '<path d="' + b.join(" ") + '" fill="none" stroke="#378add" stroke-width="2"/>';
      }
    }
    var gosterilenOklar = [];
    for (var k = 0; k < oklar.length; k += 2) {
      if (eKutusu.checked) gosterilenOklar.push(oklar[k]);
      if (bKutusu.checked) gosterilenOklar.push(oklar[k + 1]);
    }
    return eksen + gosterilenOklar.join("") + dalgalar;
  }

  function ciz() {
    var derece = +aci.value;
    var theta = derece * Math.PI / 180;
    var n1 = ters ? 1.5 : 1;
    var n2 = ters ? 1 : 1.5;
    var sinKirilma = n1 / n2 * Math.sin(theta);
    var tamYansima = sinKirilma >= 1;
    var cosGelme = Math.cos(theta);
    var cosKirilma = tamYansima ? 0 : Math.sqrt(1 - sinKirilma * sinKirilma);
    var rp = tamYansima ? 1 : (n2 * cosGelme - n1 * cosKirilma) / (n2 * cosGelme + n1 * cosKirilma);
    var yansimaGenligi = 26 * Math.max(0.25, Math.abs(rp));
    var yon = ters ? -1 : 1;
    var isiklar = [
      isin(Math.sin(theta), yon * cosGelme, -170, 170, n1, 26, "#7f77dd"),
      isin(Math.sin(theta), -yon * cosGelme, 0, 170, n1, yansimaGenligi, "#ef9f27")
    ];
    if (!tamYansima) {
      isiklar.push(isin(sinKirilma, yon * cosKirilma, 0, 165, n2, 22, "#1d9e75"));
    }
    isik.innerHTML = isiklar.join("");
    cam.setAttribute("y", ters ? "20" : "200");
    ustEtiket.textContent = ters ? "Cam" : "Hava";
    altEtiket.textContent = ters ? "Hava" : "Cam";
    svg.setAttribute("aria-label", ters
      ? "Işığın camdan havaya geçişinde yansıması ve kırılması"
      : "Işığın havadan cama geçişinde yansıması ve kırılması");
    aciDeger.textContent = derece + "°";
    okuma.textContent = "Gelme " + derece + "° · " + (tamYansima
      ? "tam iç yansıma: ışık havaya çıkamıyor"
      : "kırılma " + Math.round(Math.asin(sinKirilma) * 180 / Math.PI) +
        "° · yansıyan güç yaklaşık %" + (rp * rp * 100).toFixed(1));
  }

  aci.addEventListener("input", ciz);
  [dalga, eKutusu, bKutusu].forEach(function (kutucuk) {
    kutucuk.addEventListener("change", ciz);
  });
  C.dongu(den, kap, function (dt) {
    zaman += dt * 5;
    ciz();
  });
})();

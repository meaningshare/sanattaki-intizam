/* Evrensel kütle çekimi (kart: yasa.evrensel-kutle-cekimi). Gezegen çevresinde dairesel yörüngedeki uydu:
 * çekim kuvveti 1/r² ile azalır, yörünge hızı 1/√r ile yavaşlar. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.5, 260, 380);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var aci = 0;
  var r = C.kaydirici(den, {
    etiket: "Uzaklık r", min: 1, max: 3, adim: 0.1, deger: 1.5,
    bicim: function (v) { return C.sayi(v, 1) + " birim"; }, degisti: function () { ciz(); }
  });
  C.not(kap, "Kuvvet okunun boyu 1/r² ile, dönüş hızı 1/√r ile orantılı çizildi (dairesel yörünge). Boyutlar ve hız şematiktir.");

  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    var cx = W * 0.42, cy = H * 0.52, birim = Math.min(H * 0.15, W * 0.12);
    var rr = r.deger();
    var g = ctx.createRadialGradient(cx - 8, cy - 8, 4, cx, cy, 28);
    g.addColorStop(0, "#7fb3f0"); g.addColorStop(1, "#1f4f9a");
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, 26, 0, 7); ctx.fill();
    ctx.strokeStyle = R.cizgi; ctx.setLineDash([4, 5]);
    ctx.beginPath(); ctx.arc(cx, cy, rr * birim, 0, 7); ctx.stroke(); ctx.setLineDash([]);
    var ux = cx + rr * birim * Math.cos(aci), uy = cy - rr * birim * Math.sin(aci);
    var L = birim * 1.1 / (rr * rr);
    C.ok(ctx, ux, uy, ux + (cx - ux) / (rr * birim) * L, uy + (cy - uy) / (rr * birim) * L, R.kirmizi, 3);
    ctx.fillStyle = "#555"; ctx.beginPath(); ctx.arc(ux, uy, 7, 0, 7); ctx.fill();
    var bx = W * 0.8, by = H * 0.82, bmax = H * 0.6, bh = bmax / (rr * rr);
    ctx.fillStyle = R.kirmizi; ctx.globalAlpha = 0.85; ctx.fillRect(bx - 16, by - bh, 32, bh); ctx.globalAlpha = 1;
    ctx.strokeStyle = R.cizgi; ctx.strokeRect(bx - 16, by - bmax, 32, bmax);
    C.yazi(ctx, "çekim", bx, by + 16, { boyut: 12, renk: R.soluk, hiza: "center" });
    C.yazi(ctx, "F ∝ 1/r²", 14, 22, { boyut: 15, kalin: true });
    okuma.textContent = "r = " + C.sayi(rr, 1) + " birim → çekim, r = 1'dekinin " + C.sayi(1 / (rr * rr), 2) +
      " katı; yörünge hızı " + C.sayi(1 / Math.sqrt(rr), 2) + " katı.";
  }
  C.dongu(den, kap, function (dt) {
    aci += dt * 1.6 / Math.pow(r.deger(), 1.5);
    ciz();
  });
  t.yenidenCiz = ciz;
})();

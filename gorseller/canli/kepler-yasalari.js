/* Kepler yasaları (kart: yasa.kepler-yasalari). Güneş bir odakta; gezegen Kepler denklemiyle ilerler.
 * Renkli dilimler eşit sürelerde taranır ve alanları eşittir (ikinci yasa). */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.55, 260, 400);
  var den = C.denetim(kap);
  var M = 0, DILIM = 12, PERIYOT = 9;
  var e = C.kaydirici(den, {
    etiket: "Basıklık e", min: 0, max: 0.8, adim: 0.05, deger: 0.6,
    bicim: function (v) { return C.sayi(v, 2); }, degisti: function () { M = 0; ciz(); }
  });
  C.not(kap, "Yörünge tam bir dönüşü 9 saniyede tamamlar ve on iki eşit süreye bölünmüştür; her dilim bu sürelerden birinde taranır. Güneş ve gezegen boyutları şematiktir.");

  function konum(Mx, ex) {                       // ortalama anomali → gerçek konum (odak merkezli)
    var E = Mx;
    for (var i = 0; i < 12; i++) E -= (E - ex * Math.sin(E) - Mx) / (1 - ex * Math.cos(E));
    return [Math.cos(E) - ex, Math.sqrt(1 - ex * ex) * Math.sin(E)];
  }
  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H, ex = e.deger();
    C.temizle(t);
    var a = Math.min(W * 0.42, H * 0.38 / Math.sqrt(1 - ex * ex));
    var cy = H * 0.54, fx = W / 2 + a * ex;                    // elips ortada; Güneş sağdaki odakta
    function ek(p) { return [fx + p[0] * a, cy - p[1] * a]; }
    var tam = Math.floor(M / (2 * Math.PI / DILIM));
    for (var k = 0; k <= tam; k++) {
      var m0 = k * 2 * Math.PI / DILIM, m1 = Math.min(M, (k + 1) * 2 * Math.PI / DILIM);
      if (m1 <= m0) continue;
      ctx.fillStyle = k % 2 ? "rgba(37,99,201,0.28)" : "rgba(194,120,3,0.28)";
      ctx.beginPath(); ctx.moveTo(fx, cy);
      for (var s = 0; s <= 24; s++) { var q = ek(konum(m0 + (m1 - m0) * s / 24, ex)); ctx.lineTo(q[0], q[1]); }
      ctx.closePath(); ctx.fill();
    }
    ctx.strokeStyle = R.cizgi; ctx.beginPath();
    for (var j = 0; j <= 120; j++) { var p = ek(konum(2 * Math.PI * j / 120, ex)); if (j) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }
    ctx.stroke();
    var g = ctx.createRadialGradient(fx, cy, 2, fx, cy, 16);
    g.addColorStop(0, "#fff2a8"); g.addColorStop(1, "#f0a020");
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(fx, cy, 14, 0, 7); ctx.fill();
    var gz = ek(konum(M, ex));
    ctx.strokeStyle = "#999"; ctx.beginPath(); ctx.moveTo(fx, cy); ctx.lineTo(gz[0], gz[1]); ctx.stroke();
    ctx.fillStyle = R.mavi; ctx.beginPath(); ctx.arc(gz[0], gz[1], 7, 0, 7); ctx.fill();
    C.yazi(ctx, "Eşit sürelerde eşit alanlar: Güneş'e yakınken hızlı, uzakken yavaş", W / 2, 22, { boyut: 14, kalin: true, hiza: "center" });
  }
  C.dongu(den, kap, function (dt) {
    M += dt * 2 * Math.PI / PERIYOT;
    if (M > 2 * Math.PI) M = 0;
    ciz();
  });
  t.yenidenCiz = ciz;
})();

/* Manyetik rezonans (Rabi formülü), kart: yasa.manyetik-rezonans.
 * Larmor frekansıyla dönen çerçevede mıknatıslanma M, etkin alan B_eff = (ω₁, 0, Δω)/γ çevresinde
 * Ω = √(ω₁² + Δω²) hızıyla döner. Çevrilme olasılığı P(t) = (ω₁²/Ω²) sin²(Ωt/2).
 * Rezonansta (Δω = 0) M tam çevrilir; frekans saptıkça çevirme gücü azalır. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;

  var W1 = 2 * Math.PI * 0.25;   // görsel ω₁: rezonansta 2 saniyede tam çevirme
  var PENCERE = 8;               // grafiklerin zaman penceresi (s, görsel)
  var t = C.tuval(kap, 0.5, 280, 460);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var zaman = 0, iz = [];
  var sapma = C.kaydirici(den, {
    etiket: "Frekans sapması  Δω / ω₁", min: -4, max: 4, adim: 0.1, deger: 0,
    bicim: function (v) { return C.sayi(v, 1); }, degisti: function () { zaman = 0; iz = []; }
  });
  C.dugme(den, "Darbeyi yeniden başlat", function () { zaman = 0; iz = []; });
  C.not(kap, "Larmor frekansıyla dönen çerçeveden bakılıyor: B₀ görünmez, yalnız RF alanı (B₁) ve sapmadan " +
    "kalan artık alan etkindir. Süreler görseldir; formül karttaki Rabi formülüdür.");

  function M(tt) {
    var d = sapma.deger() * W1, om = Math.hypot(W1, d);
    var n = [W1 / om, 0, d / om];          // dönme ekseni (etkin alan yönü)
    var v = [0, 0, 1], a = om * tt;         // başlangıç: B₀ yönünde
    var c = Math.cos(a), s = Math.sin(a);
    var nv = n[0] * v[0] + n[1] * v[1] + n[2] * v[2];
    var cr = [n[1] * v[2] - n[2] * v[1], n[2] * v[0] - n[0] * v[2], n[0] * v[1] - n[1] * v[0]];
    // Rodrigues; dönüş yönü sol el (spin presesyonu gibi) için −a
    return [v[0] * c - cr[0] * s + n[0] * nv * (1 - c),
            v[1] * c - cr[1] * s + n[1] * nv * (1 - c),
            v[2] * c - cr[2] * s + n[2] * nv * (1 - c)];
  }
  function P(tt, d) {
    var om = Math.hypot(W1, d);
    return (W1 * W1) / (om * om) * Math.pow(Math.sin(om * tt / 2), 2);
  }

  function ciz() {
    var ctx = t.ctx;
    C.temizle(t);
    var kure = Math.min(t.W * 0.24, t.H * 0.36);
    var p = C.izdusum(t.W * 0.25, t.H * 0.54, kure, -0.55, 0.3);
    // küre ve eksenler
    ctx.save();
    ctx.strokeStyle = R.cizgi;
    ctx.beginPath();
    for (var k = 0; k <= 72; k++) {
      var a = k / 72 * 2 * Math.PI, q = p(Math.cos(a), Math.sin(a), 0);
      if (k === 0) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]);
    }
    ctx.stroke();
    var o = p(0, 0, 0);
    ctx.beginPath(); ctx.arc(o[0], o[1], kure, 0, 2 * Math.PI); ctx.stroke();
    ctx.restore();
    [[1.25, 0, 0, "x′"], [0, 1.25, 0, "y′"], [0, 0, 1.3, "z (B₀)"]].forEach(function (e) {
      var q = p(e[0], e[1], e[2]);
      C.ok(ctx, o[0], o[1], q[0], q[1], R.gri, 1);
      C.yazi(ctx, e[3], q[0] + 4, q[1] - 4, { renk: R.soluk, boyut: 12 });
    });
    // etkin alan
    var d = sapma.deger() * W1, om = Math.hypot(W1, d);
    var be = p(1.15 * W1 / om, 0, 1.15 * d / om);
    C.ok(ctx, o[0], o[1], be[0], be[1], R.turuncu, 2.5);
    C.yazi(ctx, "B_etkin", be[0] + 6, be[1] + 14, { renk: R.turuncu, kalin: true, boyut: 12 });
    // iz ve M
    ctx.save();
    ctx.strokeStyle = "rgba(192,57,43,0.35)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    iz.forEach(function (m, i) { var q = p(m[0], m[1], m[2]); if (i === 0) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]); });
    ctx.stroke();
    ctx.restore();
    var m = M(zaman), u = p(m[0], m[1], m[2]);
    C.ok(ctx, o[0], o[1], u[0], u[1], R.kirmizi, 3.5);
    C.yazi(ctx, "M", u[0] + 6, u[1] - 6, { renk: R.kirmizi, kalin: true, boyut: 14 });

    // P(t) grafiği
    var gx = t.W * 0.55, gw = t.W * 0.42, gh = t.H * 0.32;
    var d1 = C.eksen(ctx, { x: gx, y: 26, w: gw, h: gh }, { x0: 0, x1: PENCERE, y0: 0, y1: 1.05 },
      { baslik: "Çevrilme olasılığı P(t)", xAd: "zaman", yAd: "1" });
    var veri = [];
    for (var i = 0; i <= 200; i++) { var tt = i / 200 * PENCERE; veri.push([tt, P(tt, d)]); }
    C.egri(ctx, d1, veri, R.kirmizi, 2);
    var c = d1(zaman % PENCERE, P(zaman, d));
    ctx.fillStyle = R.kirmizi;
    ctx.beginPath(); ctx.arc(c[0], c[1], 4.5, 0, 2 * Math.PI); ctx.fill();

    // rezonans eğrisi
    var y2 = 26 + gh + 46;
    var d2 = C.eksen(ctx, { x: gx, y: y2, w: gw, h: t.H - y2 - 26 }, { x0: -4, x1: 4, y0: 0, y1: 1.05 },
      { baslik: "En büyük çevirme: ω₁² / (ω₁² + Δω²)", xAd: "Δω / ω₁" });
    var veri2 = [];
    for (var j = 0; j <= 200; j++) { var s = -4 + 8 * j / 200; veri2.push([s, 1 / (1 + s * s)]); }
    C.egri(ctx, d2, veri2, R.turuncu, 2);
    var s0 = sapma.deger(), c2 = d2(s0, 1 / (1 + s0 * s0));
    ctx.fillStyle = R.turuncu;
    ctx.beginPath(); ctx.arc(c2[0], c2[1], 5, 0, 2 * Math.PI); ctx.fill();

    var enb = 1 / (1 + s0 * s0);
    okuma.innerHTML = "<b>Δω / ω₁ = " + C.sayi(s0, 1) + " → en büyük çevrilme olasılığı " + C.sayi(enb, 2) +
      "</b> · " + (Math.abs(s0) < 0.05 ? "Rezonans: M tam çevrilir (180°)."
                                       : "Etkin alan eğildi: M bir koni çizer ve tam çevrilemez.");
  }

  t.yenidenCiz = ciz;
  C.dongu(den, kap, function (dt) {
    zaman += dt;
    if (zaman > PENCERE) { zaman = 0; iz = []; }
    iz.push(M(zaman));
    if (iz.length > 600) iz.shift();
    ciz();
  });
})();

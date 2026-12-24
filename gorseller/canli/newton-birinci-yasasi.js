/* Newton'un birinci yasası (kart: yasa.newton-birinci-yasasi). Buz üstünde kayan disk: sürtünme yokken
 * eşit zaman aralıklarında bırakılan izler eşit aralıklıdır (sabit hız); sürtünme artınca disk yavaşlar. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.34, 200, 300);
  var den = C.denetim(kap);
  var V0 = 0.3, ARALIK = 0.3;
  var x, v, izler, saat, bekle;
  var mu = C.kaydirici(den, {
    etiket: "Sürtünme", min: 0, max: 1, adim: 0.05, deger: 0,
    bicim: function (s) { return s === 0 ? "yok" : C.sayi(s, 2); }, degisti: basla
  });
  C.not(kap, "Noktalar eşit zaman aralıklarıyla bırakılır: sürtünme yokken aralar eşit kalır, yani hız sabittir. Ölçek şematiktir.");
  function basla() { x = 0.06; v = V0; izler = []; saat = 0; bekle = 0; }
  basla();

  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    var zemin = H * 0.68;
    ctx.fillStyle = mu.deger() === 0 ? "#e3f1fb" : "#efe2cf";
    ctx.fillRect(0, zemin, W, H - zemin);
    ctx.strokeStyle = R.cizgi; ctx.beginPath(); ctx.moveTo(0, zemin); ctx.lineTo(W, zemin); ctx.stroke();
    C.yazi(ctx, mu.deger() === 0 ? "buz (sürtünmesiz)" : "pürüzlü zemin", 12, H - 12, { boyut: 12, renk: R.soluk });
    izler.forEach(function (ix) {
      ctx.fillStyle = R.mavi; ctx.globalAlpha = 0.45;
      ctx.beginPath(); ctx.arc(ix * W, zemin + 10, 3.5, 0, 7); ctx.fill(); ctx.globalAlpha = 1;
    });
    var px = x * W, r = Math.max(16, H * 0.09);
    ctx.fillStyle = "#2b2f3a";
    ctx.beginPath(); ctx.ellipse(px, zemin - r * 0.35, r * 1.3, r * 0.45, 0, 0, 7); ctx.fill();
    ctx.fillStyle = "#4b5263";
    ctx.beginPath(); ctx.ellipse(px, zemin - r * 0.6, r * 1.3, r * 0.45, 0, 0, 7); ctx.fill();
    if (v > 0) {
      var L = v / V0 * W * 0.16;
      C.ok(ctx, px, zemin - r * 2.1, px + L, zemin - r * 2.1, R.mavi, 3);
      C.yazi(ctx, "hız", px + L + 6, zemin - r * 2.1 + 4, { boyut: 13, renk: R.mavi, kalin: true });
    }
    if (mu.deger() > 0 && v > 0) {
      var Lf = mu.deger() * W * 0.08 + 12;
      C.ok(ctx, px - r * 1.4, zemin - r * 0.5, px - r * 1.4 - Lf, zemin - r * 0.5, R.kirmizi, 3);
      C.yazi(ctx, "sürtünme", px - r * 1.4 - Lf, zemin - r * 0.5 - 8, { boyut: 12, renk: R.kirmizi, hiza: "center" });
    }
    C.yazi(ctx, mu.deger() === 0 ? "Net kuvvet sıfır → hız değişmez" : "Net kuvvet var → hız azalır", W / 2, 24,
      { boyut: 15, kalin: true, hiza: "center" });
  }

  C.dongu(den, kap, function (dt) {
    if (bekle > 0) { bekle -= dt; if (bekle <= 0) basla(); }
    else {
      v = Math.max(0, v - mu.deger() * 0.32 * dt);
      x += v * dt;
      saat += dt;
      if (saat >= ARALIK) { saat -= ARALIK; izler.push(x); }
      if (x > 0.93 || v === 0) bekle = 1.2;
    }
    ciz();
  });
  t.yenidenCiz = ciz;
})();

/* Coulomb yasası (kart: yasa.coulomb-yasasi). İki yük arasındaki uzaklık yavaşça değişir; kuvvet okları
 * 1/r² ile büyüyüp küçülür. Aynı yükler iter, zıt yükler çeker. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.4, 220, 320);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var zaman = 0;
  var zit = C.kutucuk(den, "Zıt yükler (+ ve −)", false, function () { ciz(); });
  C.not(kap, "Uzaklık 1 ile 3 birim arasında kendiliğinden değişir; okların boyu 1/r² ile orantılıdır. Ölçek şematiktir.");

  function yuk(ctx, x, y, isaret) {
    ctx.fillStyle = isaret > 0 ? R.kirmizi : R.mavi;
    ctx.beginPath(); ctx.arc(x, y, 18, 0, 7); ctx.fill();
    C.yazi(ctx, isaret > 0 ? "+" : "−", x, y + 7, { boyut: 22, kalin: true, renk: "#fff", hiza: "center" });
  }
  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    var r = 2 + Math.sin(zaman * 0.8), birim = W * 0.13, cx = W / 2, y = H * 0.58;
    var x1 = cx - r * birim / 2, x2 = cx + r * birim / 2;
    var L = Math.min(W * 0.2, birim * 0.9 / (r * r) + 10), iter = !zit.deger();
    if (iter) {
      C.ok(ctx, x1 - 20, y, x1 - 20 - L, y, R.metin, 3);
      C.ok(ctx, x2 + 20, y, x2 + 20 + L, y, R.metin, 3);
    } else {
      C.ok(ctx, x1 + 20, y, x1 + 20 + Math.min(L, r * birim / 2 - 24), y, R.metin, 3);
      C.ok(ctx, x2 - 20, y, x2 - 20 - Math.min(L, r * birim / 2 - 24), y, R.metin, 3);
    }
    yuk(ctx, x1, y, 1);
    yuk(ctx, x2, y, iter ? 1 : -1);
    ctx.strokeStyle = R.cizgi; ctx.setLineDash([3, 4]);
    ctx.beginPath(); ctx.moveTo(x1, y + 34); ctx.lineTo(x2, y + 34); ctx.stroke(); ctx.setLineDash([]);
    C.yazi(ctx, "r", cx, y + 50, { boyut: 13, renk: R.soluk, hiza: "center" });
    C.yazi(ctx, iter ? "Aynı yükler iter" : "Zıt yükler çeker", W / 2, 24, { boyut: 15, kalin: true, hiza: "center" });
    okuma.textContent = "r = " + C.sayi(r, 2) + " birim → kuvvet, r = 1'dekinin " + C.sayi(1 / (r * r), 2) + " katı (F ∝ 1/r²).";
  }
  C.dongu(den, kap, function (dt) { zaman += dt; ciz(); });
  t.yenidenCiz = ciz;
})();

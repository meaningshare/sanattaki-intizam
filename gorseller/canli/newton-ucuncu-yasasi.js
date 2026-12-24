/* Newton'un üçüncü yasası (kart: yasa.newton-ucuncu-yasasi). Buz üstünde birbirini iten iki patenci:
 * kuvvetler eşit ve zıt, hızlar kütleyle ters orantılı. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.4, 220, 330);
  var den = C.denetim(kap);
  var zaman = 0, ITME = 0.9, KAYMA = 2.6;
  var oran = C.kaydirici(den, {
    etiket: "Sağdakinin kütlesi", min: 1, max: 4, adim: 0.5, deger: 2,
    bicim: function (v) { return C.sayi(v, 1) + " × soldaki"; }, degisti: function () { zaman = 0; }
  });
  C.not(kap, "Kuvvet okları itme sırasında görünür ve her zaman eşit uzunluktadır. Ölçek şematiktir.");

  function kisi(ctx, x, y, r, renk, yazi) {
    ctx.fillStyle = renk;
    ctx.beginPath(); ctx.arc(x, y - r * 2.2, r * 0.55, 0, 7); ctx.fill();
    ctx.beginPath(); ctx.ellipse(x, y - r, r * 0.7, r * 1.05, 0, 0, 7); ctx.fill();
    C.yazi(ctx, yazi, x, y + 18, { boyut: 12, renk: R.soluk, hiza: "center" });
  }
  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    var zemin = H * 0.8;
    ctx.fillStyle = "#e3f1fb"; ctx.fillRect(0, zemin, W, H - zemin);
    var m2 = oran.deger(), v1 = 1, v2 = 1 / m2;
    var s = Math.max(0, zaman - ITME), hiz = W * 0.11;
    var x1 = W / 2 - 22 - v1 * hiz * s, x2 = W / 2 + 22 + v2 * hiz * s;
    var r1 = 16, r2 = 16 * Math.sqrt(m2);
    kisi(ctx, x1, zemin, r1, R.mavi, "kütle m");
    kisi(ctx, x2, zemin, Math.min(r2, 34), R.turuncu, "kütle " + C.sayi(m2, 1) + "m");
    var y = zemin - 52;
    if (zaman < ITME) {
      var L = W * 0.12;
      C.ok(ctx, x2 - 20, y, x2 - 20 + L, y, R.kirmizi, 3);
      C.ok(ctx, x1 + 20, y, x1 + 20 - L, y, R.kirmizi, 3);
      C.yazi(ctx, "F", x2 - 20 + L + 6, y + 4, { boyut: 14, renk: R.kirmizi, kalin: true });
      C.yazi(ctx, "−F", x1 + 20 - L - 24, y + 4, { boyut: 14, renk: R.kirmizi, kalin: true });
      C.yazi(ctx, "İtiyorlar: kuvvetler eşit ve zıt", W / 2, 24, { boyut: 15, kalin: true, hiza: "center" });
    } else {
      C.ok(ctx, x1, y, x1 - v1 * W * 0.14, y, R.mavi, 3);
      C.ok(ctx, x2, y, x2 + v2 * W * 0.14, y, R.turuncu, 3);
      C.yazi(ctx, "Hafif olan daha hızlı kayar (hız ∝ 1/kütle)", W / 2, 24, { boyut: 15, kalin: true, hiza: "center" });
    }
  }
  C.dongu(den, kap, function (dt) {
    zaman += dt;
    if (zaman > ITME + KAYMA) zaman = 0;
    ciz();
  });
  t.yenidenCiz = ciz;
})();

/* Newton'un ikinci yasası (kart: yasa.newton-ikinci-yasasi). Aynı F = 2 N kuvvet iki arabayı iter:
 * üstteki 1 kg, alttakinin kütlesi seçilir. İvme a = F/m. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.42, 230, 340);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var F = 2, YOL = 6, zaman = 0, bekle = 0;
  var m = C.kaydirici(den, {
    etiket: "Alttaki arabanın kütlesi", min: 1, max: 4, adim: 0.5, deger: 2,
    bicim: function (v) { return C.sayi(v, 1) + " kg"; }, degisti: function () { zaman = 0; bekle = 0; }
  });
  C.not(kap, "İki arabaya da aynı 2 N kuvvet etki ediyor; sürtünme yok. Yol 6 m kabul edildi, hareket gerçek zamanlıdır.");

  function konum(kutle) { return Math.min(YOL, 0.5 * (F / kutle) * zaman * zaman); }
  function araba(ctx, x, y, w, h, kutle, renk) {
    ctx.fillStyle = renk;
    ctx.fillRect(x, y - h, w, h);
    ctx.fillStyle = "#2b2f3a";
    ctx.beginPath(); ctx.arc(x + w * 0.25, y + 4, 6, 0, 7); ctx.arc(x + w * 0.75, y + 4, 6, 0, 7); ctx.fill();
    C.yazi(ctx, C.sayi(kutle, 1) + " kg", x + w / 2, y - h / 2 + 5, { boyut: 13, kalin: true, renk: "#fff", hiza: "center" });
  }
  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    var x0 = W * 0.12, x1 = W * 0.92, w = Math.max(54, W * 0.08);
    [[H * 0.42, 1, R.gri], [H * 0.82, m.deger(), R.mavi]].forEach(function (s) {
      var y = s[0], kutle = s[1];
      ctx.strokeStyle = R.cizgi; ctx.beginPath(); ctx.moveTo(x0 - w, y + 10); ctx.lineTo(x1 + w, y + 10); ctx.stroke();
      var px = x0 + konum(kutle) / YOL * (x1 - x0 - w);
      var h = 18 + kutle * 6;
      araba(ctx, px, y, w, h, kutle, s[2]);
      C.ok(ctx, px - 46, y - h / 2, px - 4, y - h / 2, R.kirmizi, 3);
      C.yazi(ctx, "F", px - 50, y - h / 2 - 8, { boyut: 13, renk: R.kirmizi, kalin: true });
    });
    C.yazi(ctx, "Aynı kuvvet: kütle büyüdükçe ivme küçülür", W / 2, 22, { boyut: 15, kalin: true, hiza: "center" });
    okuma.textContent = "Üstteki: a = 2 N / 1 kg = 2,0 m/s²   ·   Alttaki: a = 2 N / " + C.sayi(m.deger(), 1) +
      " kg = " + C.sayi(F / m.deger(), 2) + " m/s²";
  }
  C.dongu(den, kap, function (dt) {
    if (bekle > 0) { bekle -= dt; if (bekle <= 0) zaman = 0; }
    else { zaman += dt; if (konum(m.deger()) >= YOL) bekle = 1.2; }
    ciz();
  });
  t.yenidenCiz = ciz;
})();

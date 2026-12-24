/* Arşimet ilkesi (kart: yasa.arsimet-ilkesi). Sıvıya bırakılan blok: kaldırma kuvveti batan hacimle
 * orantılı. Yoğunluk oranı 1'den küçükse blok, batan kısmı bu orana eşit olana dek batıp yüzer. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.5, 250, 360);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var y, vy;                                   // bloğun alt yüzünün su yüzeyine göre derinliği (blok boyu = 1)
  var oran = C.kaydirici(den, {
    etiket: "Cismin yoğunluğu / sıvınınki", min: 0.2, max: 1.6, adim: 0.05, deger: 0.6,
    bicim: function (v) { return C.sayi(v, 2); }, degisti: basla
  });
  C.not(kap, "Blok yukarıdan bırakılır; sürtünme hareketi zamanla söndürür. Su seviyesindeki yükselme ve kuvvet okları şematiktir.");
  function basla() { y = -0.6; vy = 0; }
  basla();
  function batan() { return Math.max(0, Math.min(1, y)); }

  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    var tx = W * 0.25, tw = W * 0.5, taban = H * 0.94, derin = H * 0.62, blok = Math.min(H * 0.22, 70);
    var yuzey0 = taban - derin * 0.72, yukselme = batan() * blok * 0.12, yuzey = yuzey0 - yukselme;
    ctx.fillStyle = "#cfe6f5"; ctx.fillRect(tx, yuzey, tw, taban - yuzey);
    ctx.strokeStyle = R.metin; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(tx, taban - derin); ctx.lineTo(tx, taban); ctx.lineTo(tx + tw, taban); ctx.lineTo(tx + tw, taban - derin); ctx.stroke();
    ctx.lineWidth = 1;
    var bx = tx + tw / 2 - blok / 2, alt = yuzey + y * blok;
    var maxAlt = taban - 2;
    if (alt > maxAlt) alt = maxAlt;
    var renk = oran.deger() < 1 ? "#b07a3e" : "#6b6f78";
    ctx.fillStyle = renk; ctx.fillRect(bx, alt - blok, blok, blok);
    var cx = bx + blok / 2;
    var Fg = 0.5 * oran.deger(), Fk = 0.5 * batan();
    C.ok(ctx, cx - 12, alt - blok / 2, cx - 12, alt - blok / 2 + Fg * H * 0.5, R.metin, 3);
    if (Fk > 0.01) C.ok(ctx, cx + 12, alt - blok / 2, cx + 12, alt - blok / 2 - Fk * H * 0.5, R.mavi, 3);
    C.yazi(ctx, "ağırlık", cx - 18, alt - blok / 2 + Fg * H * 0.5 + 14, { boyut: 12, hiza: "right" });
    C.yazi(ctx, "kaldırma", cx + 18, alt - blok / 2 - Fk * H * 0.5 - 4, { boyut: 12, renk: R.mavi });
    C.yazi(ctx, "Kaldırma kuvveti = yeri değişen sıvının ağırlığı", W / 2, 22, { boyut: 15, kalin: true, hiza: "center" });
    okuma.textContent = oran.deger() < 1 ?
      "Yüzer: dengede batan kısım = yoğunluk oranı = %" + Math.round(oran.deger() * 100) + " (şu an %" + Math.round(batan() * 100) + ")" :
      "Batar: tamamen batsa da kaldırma kuvveti ağırlığı karşılayamaz";
  }
  C.dongu(den, kap, function (dt) {
    var n = 6, h = dt / n;
    for (var i = 0; i < n; i++) {
      var a = 6 * (oran.deger() - batan()) / Math.max(oran.deger(), 0.2) - 1.8 * vy;   // m·a = ağırlık − kaldırma − sönüm
      vy += a * h; y += vy * h;
    }
    ciz();
  });
  t.yenidenCiz = ciz;
})();

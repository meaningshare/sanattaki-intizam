/* Ohm yasası (kart: yasa.ohm-yasasi). 6 V'luk pil ve seçilen direnç: akım I = V/R. Devrede akan yükler
 * akımla orantılı hızda hareket eder. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.46, 240, 340);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var V = 6, faz = 0, N = 26;
  var Rd = C.kaydirici(den, {
    etiket: "Direnç R", min: 1, max: 12, adim: 1, deger: 3,
    bicim: function (v) { return v + " Ω"; }, degisti: function () { ciz(); }
  });
  C.not(kap, "Noktalar akımın yönünü ve büyüklüğünü gösterir (hızları I ile orantılı); gerçekte elektronlar ters yönde ve çok yavaş sürüklenir. Ölçek şematiktir.");

  function yol(W, H) {
    var x0 = W * 0.18, x1 = W * 0.82, y0 = H * 0.2, y1 = H * 0.82;
    return { x0: x0, x1: x1, y0: y0, y1: y1, cevre: 2 * (x1 - x0 + y1 - y0) };
  }
  function nokta(p, s) {
    var a = p.x1 - p.x0, b = p.y1 - p.y0;
    s = ((s % p.cevre) + p.cevre) % p.cevre;
    if (s < a) return [p.x0 + s, p.y0];
    s -= a; if (s < b) return [p.x1, p.y0 + s];
    s -= b; if (s < a) return [p.x1 - s, p.y1];
    s -= a; return [p.x0, p.y1 - s];
  }
  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H, p = yol(W, H);
    C.temizle(t);
    ctx.strokeStyle = "#8a7a5a"; ctx.lineWidth = 4; ctx.strokeRect(p.x0, p.y0, p.x1 - p.x0, p.y1 - p.y0); ctx.lineWidth = 1;
    // pil (sol kenar)
    var py = (p.y0 + p.y1) / 2;
    ctx.fillStyle = "#fffdf8"; ctx.fillRect(p.x0 - 16, py - 26, 32, 52);
    ctx.fillStyle = R.metin; ctx.fillRect(p.x0 - 16, py - 8, 32, 4); ctx.fillRect(p.x0 - 9, py + 6, 18, 4);
    C.yazi(ctx, V + " V", p.x0 - 26, py + 4, { boyut: 13, kalin: true, hiza: "right" });
    // direnç (sağ kenar)
    var ry = py, h = 54 + Rd.deger() * 3;
    ctx.fillStyle = "#fffdf8"; ctx.fillRect(p.x1 - 14, ry - h / 2, 28, h);
    ctx.strokeStyle = R.turuncu; ctx.lineWidth = 3; ctx.beginPath();
    var z = 8 + Rd.deger();
    for (var i = 0; i <= z; i++) ctx.lineTo(p.x1 + (i % 2 ? 11 : -11), ry - h / 2 + h * i / z);
    ctx.stroke(); ctx.lineWidth = 1;
    C.yazi(ctx, Rd.deger() + " Ω", p.x1 + 22, ry + 4, { boyut: 13, kalin: true });
    for (var k = 0; k < N; k++) {
      var q = nokta(p, faz + k * p.cevre / N);
      ctx.fillStyle = R.mavi; ctx.beginPath(); ctx.arc(q[0], q[1], 4, 0, 7); ctx.fill();
    }
    var I = V / Rd.deger();
    C.yazi(ctx, "I = V / R", W / 2, 22, { boyut: 15, kalin: true, hiza: "center" });
    okuma.textContent = "I = " + V + " V / " + Rd.deger() + " Ω = " + C.sayi(I, 2) + " A";
  }
  C.dongu(den, kap, function (dt) { faz += dt * (V / Rd.deger()) * 40; ciz(); });
  t.yenidenCiz = ciz;
})();

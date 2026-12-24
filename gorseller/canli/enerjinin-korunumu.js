/* Enerjinin korunumu (kart: yasa.enerjinin-korunumu). Sürtünmesiz sarkaç: kinetik ve potansiyel enerji
 * birbirine dönüşür, toplam sabit kalır. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.48, 250, 360);
  var den = C.denetim(kap);
  var th, om, TH0;
  var aci0 = C.kaydirici(den, {
    etiket: "Başlangıç açısı", min: 10, max: 80, adim: 5, deger: 50,
    bicim: function (v) { return v + "°"; }, degisti: basla
  });
  C.not(kap, "Sürtünme yok; çubuklar enerjinin toplama oranını gösterir. Salınım hızı şematiktir.");
  function basla() { TH0 = aci0.deger() * Math.PI / 180; th = TH0; om = 0; }
  basla();

  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    var px = W * 0.36, py = H * 0.1, L = H * 0.68;
    var bx = px + L * Math.sin(th), by = py + L * Math.cos(th);
    ctx.strokeStyle = R.cizgi; ctx.setLineDash([3, 5]);
    ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px, py + L + 14); ctx.stroke(); ctx.setLineDash([]);
    ctx.strokeStyle = "#555"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(bx, by); ctx.stroke(); ctx.lineWidth = 1;
    ctx.fillStyle = "#333"; ctx.beginPath(); ctx.arc(px, py, 4, 0, 7); ctx.fill();
    ctx.fillStyle = R.turuncu; ctx.beginPath(); ctx.arc(bx, by, 15, 0, 7); ctx.fill();
    var top = 1 - Math.cos(TH0), pe = (1 - Math.cos(th)) / top, ke = 1 - pe;
    var x0 = W * 0.7, taban = H * 0.86, hmax = H * 0.66, gen = Math.max(26, W * 0.045);
    [["kinetik", ke, R.kirmizi], ["potansiyel", pe, R.mavi], ["toplam", 1, R.metin]].forEach(function (c, i) {
      var x = x0 + i * (gen + 14);
      ctx.fillStyle = c[2]; ctx.globalAlpha = i === 2 ? 0.75 : 0.85;
      ctx.fillRect(x, taban - hmax * c[1], gen, hmax * c[1]); ctx.globalAlpha = 1;
      ctx.strokeStyle = R.cizgi; ctx.strokeRect(x, taban - hmax, gen, hmax);
      C.yazi(ctx, c[0], x + gen / 2, taban + 15, { boyut: 11, renk: R.soluk, hiza: "center" });
    });
    C.yazi(ctx, "Kinetik + potansiyel = sabit", 14, 22, { boyut: 15, kalin: true });
  }
  C.dongu(den, kap, function (dt) {
    var g = 9.0, n = 8, h = dt / n;
    for (var i = 0; i < n; i++) { om += -g * Math.sin(th) * h; th += om * h; }
    var top = 1 - Math.cos(TH0), pe = 1 - Math.cos(th);
    if (pe > top) th = Math.sign(th) * TH0;   // sayısal sürüklenmeyi sınırla
    ciz();
  });
  t.yenidenCiz = ciz;
})();

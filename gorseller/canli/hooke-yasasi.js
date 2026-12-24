/* Hooke yasası (kart: yasa.hooke-yasasi). Yaya bağlı kütle salınır; geri getirici kuvvet F = −kx her an
 * uzamayla orantılı ve dengeye doğrudur. Periyot T = 2π√(m/k). */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.4, 220, 320);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var zaman = 0, A = 0.7;
  var k = C.kaydirici(den, {
    etiket: "Yay sertliği k", min: 1, max: 4, adim: 0.5, deger: 1,
    bicim: function (v) { return C.sayi(v, 1) + " k₀"; }, degisti: function () { zaman = 0; }
  });
  C.not(kap, "Kütle sabit; yay sertleştikçe kuvvet büyür ve salınım hızlanır (T ∝ 1/√k). Okun boyu kuvvetle orantılıdır; ölçek şematiktir.");

  function yay(ctx, x0, x1, y, n) {
    ctx.strokeStyle = "#555"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x0, y);
    var adim = (x1 - x0) / (n * 2);
    for (var i = 1; i < n * 2; i++) ctx.lineTo(x0 + adim * i, y + (i % 2 ? -12 : 12));
    ctx.lineTo(x1, y); ctx.stroke(); ctx.lineWidth = 1;
  }
  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    var duvar = 30, y = H * 0.58, denge = W * 0.5, olcek = W * 0.22;
    var w = Math.sqrt(k.deger()) * 2.2, x = A * Math.cos(w * zaman);
    ctx.fillStyle = "#cbbf9f"; ctx.fillRect(0, y - 50, duvar, 100);
    ctx.fillStyle = "#efe7d4"; ctx.fillRect(0, y + 26, W, 6);
    ctx.strokeStyle = R.yesil; ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.moveTo(denge, y - 60); ctx.lineTo(denge, y + 40); ctx.stroke(); ctx.setLineDash([]);
    C.yazi(ctx, "denge", denge, y - 66, { boyut: 12, renk: R.yesil, hiza: "center" });
    var bx = denge + x * olcek, bw = 46;
    yay(ctx, duvar, bx - bw / 2, y, 9);
    ctx.fillStyle = R.mavi; ctx.fillRect(bx - bw / 2, y - 24, bw, 48);
    C.yazi(ctx, "m", bx, y + 5, { boyut: 15, kalin: true, renk: "#fff", hiza: "center" });
    var F = -k.deger() * x, L = F * W * 0.07;
    if (Math.abs(L) > 4) C.ok(ctx, bx, y - 36, bx + L, y - 36, R.kirmizi, 3);
    C.yazi(ctx, "F = −k·x : kuvvet hep dengeye doğru", W / 2, 22, { boyut: 15, kalin: true, hiza: "center" });
    okuma.textContent = "Periyot, k = k₀'dakinin " + C.sayi(1 / Math.sqrt(k.deger()), 2) + " katı";
  }
  C.dongu(den, kap, function (dt) { zaman += dt; ciz(); });
  t.yenidenCiz = ciz;
})();

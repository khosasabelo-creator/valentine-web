const noBtn = document.getElementById("noBtn");
const yesBtn = document.getElementById("yesBtn");
const status = document.getElementById("status");
const btnArea = document.getElementById("btnArea");
const yesForm = document.getElementById("yesForm");

let noAttempts = 0;
let noGone = false;
let growTimer = null;

function clamp(v, a, b){ return Math.max(a, Math.min(b, v)); }

function dodgeNo(){
  const area = btnArea.getBoundingClientRect();
  const yes = yesBtn.getBoundingClientRect();
  const no = noBtn.getBoundingClientRect();

  const mx = window._mx ?? (area.left + area.width/2);
  const my = window._my ?? (area.top + area.height/2);

  const noCenterX = no.left + no.width/2;
  const noCenterY = no.top + no.height/2;

  let dx = noCenterX - mx;
  let dy = noCenterY - my;
  if (dx === 0 && dy === 0) dx = 1;

  const mag = Math.max(1, Math.hypot(dx, dy));
  const ux = dx / mag;
  const uy = dy / mag;

  const dist = 120 + noAttempts * 10;
  const jitter = (Math.random()*80 - 40);

  let tx = (noBtn.offsetLeft + ux*dist + (-uy)*jitter);
  let ty = (noBtn.offsetTop  + uy*dist + (ux)*jitter);

  tx = clamp(tx, 0, area.width - no.width);
  ty = clamp(ty, 0, area.height - no.height);

  const yesLocalX = yes.left - area.left;
  const yesLocalY = yes.top - area.top;
  const overlaps = (x,y) => !(x+no.width < yesLocalX || x > yesLocalX+yes.width || y+no.height < yesLocalY || y > yesLocalY+yes.height);

  let tries = 0;
  while (overlaps(tx,ty) && tries < 25){
    const j = (Math.random()*160 - 80);
    tx = clamp((noBtn.offsetLeft + ux*dist + (-uy)*j), 0, area.width - no.width);
    ty = clamp((noBtn.offsetTop  + uy*dist + (ux)*j), 0, area.height - no.height);
    tries++;
  }

  noBtn.style.position = "absolute";
  noBtn.style.transition = "left .26s ease, top .26s ease";
  noBtn.style.left = `${tx}px`;
  noBtn.style.top  = `${ty}px`;
}

function shakeFallFade(){
  noBtn.style.position = "absolute";
  noBtn.style.transition = "transform .08s linear";
  let shakes = 0;
  const shakeInterval = setInterval(() => {
    shakes++;
    const amt = (shakes % 2 === 0) ? -7 : 7;
    noBtn.style.transform = `translateX(${amt}px)`;
    if (shakes >= 10){
      clearInterval(shakeInterval);
      noBtn.style.transform = "translateX(0px)";
      noBtn.style.transition = "top .9s ease-in, opacity .9s ease-in";
      noBtn.style.opacity = "0";
      noBtn.style.top = "160px";
      setTimeout(() => {
        noBtn.style.display = "none";
        noGone = true;
        startYesGrowth();
      }, 920);
    }
  }, 35);
}

function startYesGrowth(){
  if (growTimer) return;

  const rect = yesBtn.getBoundingClientRect();

  yesBtn.style.position = "fixed";
  yesBtn.style.left = `${rect.left}px`;
  yesBtn.style.top = `${rect.top}px`;
  yesBtn.style.width = `${rect.width}px`;
  yesBtn.style.height = `${rect.height}px`;
  yesBtn.style.zIndex = "9999";

  growTimer = setInterval(() => {
    const r = yesBtn.getBoundingClientRect();
    const stepW = 40, stepH = 28;

    let newW = r.width + stepW;
    let newH = r.height + stepH;

    const maxW = window.innerWidth;
    const maxH = window.innerHeight;

    if (newW >= maxW && newH >= maxH){
      newW = maxW;
      newH = maxH;
      clearInterval(growTimer);
      growTimer = null;
    }

    yesBtn.style.width = `${newW}px`;
    yesBtn.style.height = `${newH}px`;
    yesBtn.style.left = `${(maxW - newW)/2}px`;
    yesBtn.style.top  = `${(maxH - newH)/2}px`;
  }, 200);
}

window.addEventListener("mousemove", (e) => {
  window._mx = e.clientX;
  window._my = e.clientY;
});

noBtn.addEventListener("click", () => {
  if (noGone) return;
  noAttempts++;

  if (noAttempts <= 10){
    status.textContent = window.NO_MESSAGES[Math.floor(Math.random()*window.NO_MESSAGES.length)];
    dodgeNo();
    return;
  }

  status.textContent = "";
  noBtn.textContent = "No 💔";
  shakeFallFade();
});

yesBtn.addEventListener("click", () => {
  if (growTimer){
    clearInterval(growTimer);
    growTimer = null;
  }
  yesForm.submit();
});

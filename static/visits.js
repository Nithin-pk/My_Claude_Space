// Counts a visit in GoatCounter: https://gymformguide.goatcounter.com
// Sends only the page's fixed address and title, the site the visitor came
// from and the screen width. It never sends what someone typed in a search.
(() => {
  const LIVE_SITE = "my-claude-space.onrender.com";
  const COUNTER = "https://gymformguide.goatcounter.com/count";

  // Visits to a copy running on your own computer aren't counted.
  if (location.hostname !== LIVE_SITE) return;

  const { visitPath, visitTitle } = document.currentScript.dataset;
  const visit = new URLSearchParams({
    p: visitPath,
    t: visitTitle,
    s: screen.width,
    rnd: Math.random().toString(36).slice(2, 7),
  });

  // 153 is GoatCounter's code for an automated browser.
  if (navigator.webdriver) visit.set("b", "153");

  // Moving between our own pages isn't a referral, and could contain a search.
  if (document.referrer) {
    const from = new URL(document.referrer);
    if (from.hostname !== LIVE_SITE) visit.set("r", from.origin);
  }

  navigator.sendBeacon?.(`${COUNTER}?${visit}`);
})();

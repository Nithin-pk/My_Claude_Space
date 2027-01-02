// Saves the guide for use without internet, and offers to add it to the home screen.
const installCard = document.querySelector("[data-install]");
const HIDE_INSTALL_KEY = "hide-install";
const HIDE_INSTALL_MS = 7 * 24 * 60 * 60 * 1000;

navigator.serviceWorker?.register("/service-worker.js").catch(() => {});
navigator.serviceWorker?.ready.then(() => {
  document.querySelector("[data-offline-ready]").hidden = false;
});

function wasHidden() {
  try {
    return Date.now() - Number(localStorage.getItem(HIDE_INSTALL_KEY)) < HIDE_INSTALL_MS;
  } catch {
    return false;
  }
}

if (installCard) {
  const showLink = document.querySelector("[data-install-show]");
  const installButton = installCard.querySelector("[data-install-button]");
  const isInstalled = matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  // iPads say they are Macs, but Macs have no touch screen.
  const isApple = /iPhone|iPad|iPod/.test(navigator.userAgent)
    || (navigator.userAgent.includes("Macintosh") && navigator.maxTouchPoints > 1);
  let prompt = null;

  // The card takes a break after "Not now", but the link in the footer always brings it back.
  function offerInstall() {
    showLink.hidden = false;
    installCard.hidden = wasHidden();
  }

  function stopOffering() {
    showLink.hidden = true;
    installCard.hidden = true;
  }

  // Apple has no install button for web apps, so explain the steps instead.
  if (isApple && !isInstalled) {
    installCard.querySelector("[data-install-apple]").hidden = false;
    offerInstall();
  }

  // Chrome, Edge and Samsung Internet send this when the app can be installed.
  window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    prompt = event;
    installButton.hidden = false;
    offerInstall();
  });

  installButton.addEventListener("click", async () => {
    if (!prompt) return;
    prompt.prompt();
    await prompt.userChoice;
    // Each prompt works only once. The browser sends a new one if it can be offered again.
    prompt = null;
    stopOffering();
  });

  window.addEventListener("appinstalled", stopOffering);

  showLink.addEventListener("click", () => {
    installCard.hidden = false;
    installCard.scrollIntoView({ block: "center" });
    installCard.focus({ preventScroll: true });
  });

  installCard.querySelector("[data-install-hide]").addEventListener("click", () => {
    installCard.hidden = true;
    try {
      localStorage.setItem(HIDE_INSTALL_KEY, String(Date.now()));
    } catch {
      // It stays hidden until the next page.
    }
  });
}

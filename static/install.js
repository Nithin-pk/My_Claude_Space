// Saves the guide for use without internet, and offers to add it to the home screen.
const installCard = document.querySelector("[data-install]");
const HIDE_INSTALL_KEY = "hide-install";

navigator.serviceWorker?.register("/service-worker.js").catch(() => {});
navigator.serviceWorker?.ready.then(() => {
  document.querySelector("[data-offline-ready]").hidden = false;
});

function wasHidden() {
  try {
    return localStorage.getItem(HIDE_INSTALL_KEY) !== null;
  } catch {
    return false;
  }
}

if (installCard) {
  const installButton = installCard.querySelector("[data-install-button]");
  const isInstalled = matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  // iPads say they are Macs, but Macs have no touch screen.
  const isApple = /iPhone|iPad|iPod/.test(navigator.userAgent)
    || (navigator.userAgent.includes("Macintosh") && navigator.maxTouchPoints > 1);
  let prompt = null;

  // Apple has no install button for web apps, so explain the steps instead.
  if (isApple && !isInstalled && !wasHidden()) {
    installCard.querySelector("[data-install-apple]").hidden = false;
    installCard.hidden = false;
  }

  // Chrome, Edge and Samsung Internet send this when the app can be installed.
  window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    if (wasHidden()) return;
    prompt = event;
    installButton.hidden = false;
    installCard.hidden = false;
  });

  installButton.addEventListener("click", async () => {
    if (!prompt) return;
    prompt.prompt();
    await prompt.userChoice;
    // Each prompt works only once.
    prompt = null;
    installCard.hidden = true;
  });

  window.addEventListener("appinstalled", () => {
    installCard.hidden = true;
  });

  installCard.querySelector("[data-install-hide]").addEventListener("click", () => {
    installCard.hidden = true;
    try {
      localStorage.setItem(HIDE_INSTALL_KEY, "yes");
    } catch {
      // It stays hidden until the next page.
    }
  });
}

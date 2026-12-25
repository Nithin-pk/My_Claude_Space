document.querySelectorAll("[data-motion-demo]").forEach((demo) => {
  const toggle = demo.querySelector("[data-motion-toggle]");
  // People who prefer reduced motion get a still image until they press play.
  let playing = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function render() {
    demo.classList.toggle("is-playing", playing);
    demo.classList.toggle("is-paused", !playing);
    toggle.textContent = playing ? "Pause" : "Play";
    toggle.setAttribute("aria-label", `${playing ? "Pause" : "Play"} animation`);
  }

  toggle.addEventListener("click", () => {
    playing = !playing;
    render();
  });

  toggle.hidden = false;
  render();
});

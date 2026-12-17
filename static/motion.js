(() => {
  const header = document.querySelector(".top");
  if (header) {
    const syncHeader = () => header.classList.toggle("is-scrolled", window.scrollY > 8);
    syncHeader();
    window.addEventListener("scroll", syncHeader, { passive: true });
  }

  const reveals = Array.from(document.querySelectorAll("[data-reveal]"));
  if (!reveals.length) return;

  if (!document.documentElement.classList.contains("motion") || !("IntersectionObserver" in window)) {
    reveals.forEach((element) => element.classList.add("is-visible"));
    return;
  }

  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add("is-visible");
      observer.unobserve(entry.target);
    }
  }, { rootMargin: "0px 0px -7% 0px", threshold: 0.08 });

  reveals.forEach((element) => observer.observe(element));
})();

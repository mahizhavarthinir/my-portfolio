/**
 * Mahizhavarthini R — Editorial Studio Portfolio Controller
 * System Preloader (0% -> 100%), Hero Headline Cycling, Subtle Ambient Canvas,
 * Skill/Project Filters, Self-Drawing Timeline, Lightbox, Ctrl+K, Contact & AI Chat.
 */

const REDUCED_MOTION = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const FINE_POINTER = window.matchMedia("(pointer: fine)").matches;

document.addEventListener("DOMContentLoaded", () => {
  initSystemPreloader();
  initMobileNav();
  initThemeModeToggle();
  initScrollHeaderAndProgress();
  initSmoothScroll();
  initActiveNavHighlight();
  initHeroCanvas();
  initHeroIntroVideo();
  initHeroHeadlineCycling();
  initCursorAndSpotlights();
  initParallaxAndMagnetics();
  initScrollRevealAndCounters();
  initSkillFilters();
  initProjectFilters();
  initProjectsHorizontalPingPong();
  initScrollTimelines();
  initCommandPalette();
  initContactForm();
  initAiChatWidget();
});

/* --------------------------------------------------------------------------
   1. System Initialization Preloader (0% -> 100%)
   -------------------------------------------------------------------------- */
function initSystemPreloader() {
  const preloader = document.getElementById("systemPreloader");
  const percentEl = document.getElementById("preloaderPercent");
  const fillEl = document.getElementById("preloaderBarFill");
  const statusEl = document.getElementById("preloaderStatusText");
  if (!preloader) return;

  if (REDUCED_MOTION) {
    preloader.remove();
    return;
  }

  let current = 0;
  const stepMs = 22;
  const timer = window.setInterval(() => {
    current = Math.min(100, current + (current < 70 ? 4 : 3));
    if (percentEl) percentEl.textContent = `${current}%`;
    if (fillEl) fillEl.style.width = `${current}%`;
    if (statusEl && current >= 100) statusEl.textContent = "SYSTEM READY";

    if (current >= 100) {
      window.clearInterval(timer);
      window.setTimeout(() => {
        preloader.classList.add("is-done");
        window.setTimeout(() => preloader.remove(), 700);
      }, 220);
    }
  }, stepMs);
}

/* --------------------------------------------------------------------------
   2. Mobile Navigation Drawer
   -------------------------------------------------------------------------- */
function initMobileNav() {
  const toggleBtn = document.getElementById("navToggle");
  const navMenu = document.getElementById("navMenu");
  if (!toggleBtn || !navMenu) return;

  const closeMenu = () => {
    navMenu.classList.remove("is-open");
    toggleBtn.setAttribute("aria-expanded", "false");
  };

  toggleBtn.addEventListener("click", () => {
    const isOpen = navMenu.classList.toggle("is-open");
    toggleBtn.setAttribute("aria-expanded", String(isOpen));
  });

  navMenu.querySelectorAll("a").forEach((link) => link.addEventListener("click", closeMenu));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeMenu();
  });
}

/* --------------------------------------------------------------------------
   3. Dark / Light Theme Toggle
   -------------------------------------------------------------------------- */
function initThemeModeToggle() {
  const toggleBtn = document.getElementById("themeModeToggle");
  const storageKey = "studio-color-scheme";

  const applyScheme = (scheme) => {
    const mode = scheme === "light" ? "light" : "dark";
    document.documentElement.setAttribute("data-color-scheme", mode);
    toggleBtn?.setAttribute("aria-pressed", String(mode === "light"));
  };

  applyScheme(window.localStorage.getItem(storageKey) || "dark");

  const toggleScheme = () => {
    const current = document.documentElement.getAttribute("data-color-scheme") || "dark";
    const next = current === "dark" ? "light" : "dark";
    window.localStorage.setItem(storageKey, next);
    applyScheme(next);
  };

  toggleBtn?.addEventListener("click", toggleScheme);
  window.__togglePortfolioTheme = toggleScheme;
}

/* --------------------------------------------------------------------------
   4. Scroll Progress Bar & Shrinking Navbar
   -------------------------------------------------------------------------- */
function initScrollHeaderAndProgress() {
  const header = document.querySelector(".site-header");
  const progressBar = document.getElementById("scrollProgress");

  const update = () => {
    const y = window.scrollY || window.pageYOffset;
    header?.classList.toggle("is-scrolled", y > 24);
    if (progressBar) {
      const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
      const ratio = maxScroll > 0 ? Math.min(1, Math.max(0, y / maxScroll)) : 0;
      progressBar.style.transform = `scaleX(${ratio})`;
    }
  };

  update();
  window.addEventListener("scroll", update, { passive: true });
}

/* --------------------------------------------------------------------------
   5. Smooth Scrolling & Active Section Highlighting
   -------------------------------------------------------------------------- */
function initSmoothScroll() {
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", (event) => {
      const targetId = anchor.getAttribute("href");
      if (!targetId || targetId === "#") return;
      const targetEl = document.querySelector(targetId);
      if (!targetEl) return;

      event.preventDefault();
      targetEl.scrollIntoView({ behavior: REDUCED_MOTION ? "auto" : "smooth", block: "start" });
    });
  });
}

function initActiveNavHighlight() {
  const sections = document.querySelectorAll("main section[id]");
  const navLinks = document.querySelectorAll(".nav-links a[href^='#']");
  if (!sections.length || !navLinks.length || !("IntersectionObserver" in window)) return;

  const setActive = (id) => {
    navLinks.forEach((link) => {
      link.classList.toggle("active", link.getAttribute("href") === `#${id}`);
    });
  };

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) setActive(entry.target.id);
      });
    },
    { rootMargin: "-40% 0px -50% 0px" }
  );

  sections.forEach((sec) => observer.observe(sec));
}

/* --------------------------------------------------------------------------
   6. Subtle Studio Particle / Constellation Canvas (Pauses When Hidden)
   -------------------------------------------------------------------------- */
function initHeroCanvas() {
  const canvas = document.getElementById("heroCanvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  let width = 0;
  let height = 0;
  let nodes = [];
  let rafId = null;

  const resize = () => {
    const rect = canvas.parentElement.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = rect.width;
    height = rect.height;
    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const count = Math.min(36, Math.max(16, Math.floor(width / 36)));
    nodes = Array.from({ length: count }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.25,
      vy: (Math.random() - 0.5) * 0.25,
      r: Math.random() * 1.4 + 0.9,
    }));
  };

  const drawFrame = () => {
    ctx.clearRect(0, 0, width, height);
    const isLight = document.documentElement.getAttribute("data-color-scheme") === "light";
    const rgb = isLight ? "4, 120, 87" : "16, 217, 146";
    const crimsonRgb = isLight ? "185, 28, 46" : "220, 38, 62";

    nodes.forEach((n, i) => {
      if (!REDUCED_MOTION) {
        n.x += n.vx;
        n.y += n.vy;
        if (n.x < 0 || n.x > width) n.vx *= -1;
        if (n.y < 0 || n.y > height) n.vy *= -1;
      }

      ctx.beginPath();
      ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(${i % 3 === 0 ? crimsonRgb : rgb}, 0.52)`;
      ctx.fill();

      for (let j = i + 1; j < nodes.length; j += 1) {
        const m = nodes[j];
        const dist = Math.hypot(n.x - m.x, n.y - m.y);
        if (dist < 130) {
          ctx.beginPath();
          ctx.moveTo(n.x, n.y);
          ctx.lineTo(m.x, m.y);
          ctx.strokeStyle = `rgba(${rgb}, ${((1 - dist / 130) * 0.14).toFixed(3)})`;
          ctx.lineWidth = 1;
          ctx.stroke();
        }
      }
    });
  };

  const loop = () => {
    if (document.hidden || REDUCED_MOTION) return;
    drawFrame();
    rafId = window.requestAnimationFrame(loop);
  };

  const start = () => {
    if (rafId !== null) window.cancelAnimationFrame(rafId);
    if (REDUCED_MOTION) {
      drawFrame();
      return;
    }
    if (!document.hidden) rafId = window.requestAnimationFrame(loop);
  };

  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      if (rafId !== null) {
        window.cancelAnimationFrame(rafId);
        rafId = null;
      }
    } else {
      start();
    }
  });

  window.addEventListener("resize", () => {
    resize();
    if (REDUCED_MOTION) drawFrame();
  });

  resize();
  start();
}

/* --------------------------------------------------------------------------
   7. Hero Giant Title Cycling (Matches Video Frame 00:09 - 00:15)
   -------------------------------------------------------------------------- */
function initHeroHeadlineCycling() {
  const titleEl = document.getElementById("heroCycleTitle");
  if (!titleEl || REDUCED_MOTION) return;

  let titles = [];
  try {
    titles = JSON.parse(titleEl.dataset.titles || "[]");
  } catch {
    titles = [];
  }
  if (!Array.isArray(titles) || titles.length < 2) return;

  let idx = 0;
  window.setInterval(() => {
    if (document.hidden) return;
    titleEl.classList.add("is-swapping");
    window.setTimeout(() => {
      idx = (idx + 1) % titles.length;
      const [line1, line2] = titles[idx].split("\n");
      titleEl.innerHTML = `<span class="title-line-solid">${line1 || ""}</span><span class="title-line-muted">${line2 || ""}</span>`;
      titleEl.classList.remove("is-swapping");
    }, 280);
  }, 3000);
}

/* --------------------------------------------------------------------------
   8. Custom Cursor & Card Spotlight
   -------------------------------------------------------------------------- */
function initCursorAndSpotlights() {
  document.querySelectorAll(".spotlight-card").forEach((card) => {
    card.addEventListener("mousemove", (event) => {
      const rect = card.getBoundingClientRect();
      card.style.setProperty("--mouse-x", `${event.clientX - rect.left}px`);
      card.style.setProperty("--mouse-y", `${event.clientY - rect.top}px`);
    });
  });

  if (!FINE_POINTER || REDUCED_MOTION) return;

  const dot = document.getElementById("cursorDot");
  const trail = document.getElementById("cursorTrail");
  if (!dot || !trail) return;

  let tx = -100;
  let ty = -100;
  let gx = -100;
  let gy = -100;

  document.addEventListener("mousemove", (event) => {
    tx = event.clientX;
    ty = event.clientY;
    dot.style.opacity = "1";
    trail.style.opacity = "1";
    dot.style.transform = `translate3d(${tx - 4}px, ${ty - 4}px, 0)`;

    const activeTarget = event.target?.closest?.(".project-card, .btn, .hero-portrait-stage, a");
    trail.classList.toggle("is-ai-active", Boolean(activeTarget));
  });

  document.addEventListener("mouseleave", () => {
    dot.style.opacity = "0";
    trail.style.opacity = "0";
  });

  const animateTrail = () => {
    gx += (tx - gx) * 0.16;
    gy += (ty - gy) * 0.16;
    const offset = trail.classList.contains("is-ai-active") ? 25 : 17;
    trail.style.transform = `translate3d(${gx - offset}px, ${gy - offset}px, 0)`;
    if (!document.hidden) window.requestAnimationFrame(animateTrail);
  };
  window.requestAnimationFrame(animateTrail);
}

/* --------------------------------------------------------------------------
   9. Cursor AI 3D Image Parallax & Magnetic Buttons
   -------------------------------------------------------------------------- */
function initParallaxAndMagnetics() {
  if (!FINE_POINTER || REDUCED_MOTION) return;

  const portrait = document.getElementById("heroPortraitParallax");
  if (portrait) {
    const hero = portrait.closest(".hero-section");
    const portraitLayers = portrait.querySelectorAll(".hero-portrait-img");
    hero?.addEventListener("mousemove", (event) => {
      const rect = hero.getBoundingClientRect();
      const nx = (event.clientX - rect.left) / rect.width - 0.5;
      const ny = (event.clientY - rect.top) / rect.height - 0.5;
      portrait.style.transform = `perspective(1000px) rotateY(${(nx * 9).toFixed(2)}deg) rotateX(${(-ny * 7).toFixed(2)}deg) translate3d(${(nx * 14).toFixed(1)}px, ${(ny * 10).toFixed(1)}px, 0)`;
      portraitLayers.forEach((layer) => {
        layer.style.setProperty("--portrait-x", `${(-nx * 14).toFixed(1)}px`);
        layer.style.setProperty("--portrait-y", `${(-ny * 10).toFixed(1)}px`);
      });
    });
    hero?.addEventListener("mouseleave", () => {
      portrait.style.transform = "";
      portraitLayers.forEach((layer) => {
        layer.style.setProperty("--portrait-x", "0px");
        layer.style.setProperty("--portrait-y", "0px");
      });
    });
  }

  // Interactive 3D tilt + moving image depth on every project card
  document.querySelectorAll(".project-card").forEach((card) => {
    const mediaImg = card.querySelector(".project-media img");
    card.addEventListener("mousemove", (event) => {
      const rect = card.getBoundingClientRect();
      const nx = (event.clientX - rect.left) / rect.width - 0.5;
      const ny = (event.clientY - rect.top) / rect.height - 0.5;
      card.style.transform = `perspective(950px) rotateY(${(nx * 10).toFixed(2)}deg) rotateX(${(-ny * 8).toFixed(2)}deg) translateY(-5px)`;
      if (mediaImg) {
        mediaImg.style.setProperty("--img-x", `${(-nx * 20).toFixed(1)}px`);
        mediaImg.style.setProperty("--img-y", `${(-ny * 14).toFixed(1)}px`);
        mediaImg.style.setProperty("--img-scale", "1.1");
      }
    });
    card.addEventListener("mouseleave", () => {
      card.style.transform = "";
      if (mediaImg) {
        mediaImg.style.setProperty("--img-x", "0px");
        mediaImg.style.setProperty("--img-y", "0px");
        mediaImg.style.setProperty("--img-scale", "1.03");
      }
    });
  });

  document.querySelectorAll(".magnetic-btn").forEach((btn) => {
    btn.addEventListener("mousemove", (event) => {
      const rect = btn.getBoundingClientRect();
      const dx = (event.clientX - rect.left - rect.width / 2) * 0.16;
      const dy = (event.clientY - rect.top - rect.height / 2) * 0.16;
      btn.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0)`;
    });
    btn.addEventListener("mouseleave", () => {
      btn.style.transform = "";
    });
  });
}

/* --------------------------------------------------------------------------
   10. Scroll Reveal & Animated Stat Counters
   -------------------------------------------------------------------------- */
function initScrollRevealAndCounters() {
  const revealEls = document.querySelectorAll(".reveal");

  const animateStat = (el) => {
    if (el.dataset.animated === "true") return;
    el.dataset.animated = "true";

    const target = Number(el.dataset.count || 0);
    const prefix = el.dataset.prefix || "";
    const suffix = el.dataset.suffix || "";
    const decimals = Number(el.dataset.decimals || 0);

    if (REDUCED_MOTION) {
      el.textContent = `${prefix}${target.toFixed(decimals)}${suffix}`;
      return;
    }

    const duration = 700;
    const start = performance.now();
    const step = (now) => {
      const progress = Math.min(1, (now - start) / duration);
      const val = target * progress;
      el.textContent = `${prefix}${val.toFixed(decimals)}${suffix}`;
      if (progress < 1) window.requestAnimationFrame(step);
      else el.textContent = `${prefix}${target.toFixed(decimals)}${suffix}`;
    };
    window.requestAnimationFrame(step);
  };

  if (!("IntersectionObserver" in window)) {
    revealEls.forEach((el) => el.classList.add("is-visible"));
    document.querySelectorAll(".stat-value[data-count]").forEach(animateStat);
    return;
  }

  const observer = new IntersectionObserver(
    (entries, obs) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        entry.target.querySelectorAll(".stat-value[data-count]").forEach(animateStat);
        obs.unobserve(entry.target);
      });
    },
    { threshold: 0.12, rootMargin: "0px 0px -30px 0px" }
  );

  revealEls.forEach((el) => observer.observe(el));
}

/* --------------------------------------------------------------------------
   11. Skill Category Filter Tabs
   -------------------------------------------------------------------------- */
function initSkillFilters() {
  const tabs = document.querySelectorAll("[data-skill-filter]");
  const blocks = document.querySelectorAll(".tech-group-block[data-skill-group]");
  if (!tabs.length || !blocks.length) return;

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const selected = tab.dataset.skillFilter;
      tabs.forEach((btn) => {
        const active = btn === tab;
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-selected", String(active));
      });

      blocks.forEach((block) => {
        const show = selected === "All" || block.dataset.skillGroup === selected;
        block.classList.toggle("is-hidden-group", !show);
      });
    });
  });
}

/* --------------------------------------------------------------------------
   12. Project Tech-Tag Filter
   -------------------------------------------------------------------------- */
function initProjectFilters() {
  const pills = document.querySelectorAll(".filter-pill[data-project-filter]");
  const cards = document.querySelectorAll("#projectsGrid .project-card");
  if (!pills.length || !cards.length) return;

  pills.forEach((pill) => {
    pill.addEventListener("click", () => {
      const filter = pill.dataset.projectFilter;
      pills.forEach((btn) => btn.classList.toggle("is-active", btn === pill));

      cards.forEach((card) => {
        let tags = [];
        try {
          tags = JSON.parse(card.dataset.tags || "[]");
        } catch {
          tags = [];
        }
        const show = filter === "All" || tags.includes(filter);
        card.classList.toggle("is-filtered-out", !show);
      });

      window.__resetProjectsCarousel?.();
    });
  });
}

/* --------------------------------------------------------------------------
   12b. Smooth Infinite Horizontal Ping-Pong Carousel for Projects
        (Right -> Left, then smoothly reverses Left -> Right; pauses on hover)
   -------------------------------------------------------------------------- */
function initProjectsHorizontalPingPong() {
  const viewport = document.getElementById("projectsCarouselViewport");
  const track = document.getElementById("projectsGrid");
  if (!viewport || !track) return;

  let progress = 0; // 0 = left edge (start), 1 = right end (shifted left)
  let direction = 1; // 1 = moving right-to-left, -1 = reversing left-to-right
  let isPaused = false;
  let lastTime = null;
  let rafId = null;

  const getMaxOffset = () => Math.max(0, track.scrollWidth - viewport.clientWidth);

  const easeInOutSine = (t) => -(Math.cos(Math.PI * t) - 1) / 2;

  const renderPosition = () => {
    const maxOffset = getMaxOffset();
    if (maxOffset <= 0) {
      track.style.transform = "translate3d(0, 0, 0)";
      return;
    }
    const eased = easeInOutSine(progress);
    const x = -(eased * maxOffset);
    track.style.transform = `translate3d(${x.toFixed(2)}px, 0, 0)`;
  };

  const step = (now) => {
    if (lastTime === null) lastTime = now;
    const dt = Math.min(0.05, (now - lastTime) / 1000);
    lastTime = now;

    if (!REDUCED_MOTION && !document.hidden && !isPaused) {
      const maxOffset = getMaxOffset();
      if (maxOffset > 0) {
        const speedPxPerSec = 42;
        const durationSec = Math.max(8, maxOffset / speedPxPerSec);
        progress += (dt / durationSec) * direction;

        if (progress >= 1) {
          progress = 1;
          direction = -1;
        } else if (progress <= 0) {
          progress = 0;
          direction = 1;
        }
        renderPosition();
      } else {
        track.style.transform = "translate3d(0, 0, 0)";
      }
    }

    rafId = window.requestAnimationFrame(step);
  };

  // Pause smoothly when hovering over any project card or project image
  track.querySelectorAll(".project-card, .project-media").forEach((el) => {
    el.addEventListener("mouseenter", () => { isPaused = true; });
    el.addEventListener("mouseleave", () => { isPaused = false; });
  });

  viewport.addEventListener("focusin", () => { isPaused = true; });
  viewport.addEventListener("focusout", () => { isPaused = false; });

  window.addEventListener("resize", renderPosition);
  document.addEventListener("visibilitychange", () => {
    lastTime = null;
  });

  window.__resetProjectsCarousel = () => {
    progress = 0;
    direction = 1;
    lastTime = null;
    renderPosition();
  };

  renderPosition();
  if (!REDUCED_MOTION && rafId === null) {
    rafId = window.requestAnimationFrame(step);
  }
}

/* --------------------------------------------------------------------------
   13. Self-Drawing Education Timeline
   -------------------------------------------------------------------------- */
function initScrollTimelines() {
  const timelines = document.querySelectorAll("[data-scroll-timeline]");
  if (!timelines.length) return;

  const update = () => {
    const vh = window.innerHeight || 800;
    timelines.forEach((tl) => {
      const rect = tl.getBoundingClientRect();
      const raw = (vh * 0.72 - rect.top) / Math.max(120, rect.height);
      const progress = Math.max(0.15, Math.min(1, raw));
      tl.style.setProperty("--timeline-progress", progress.toFixed(3));
    });
  };

  update();
  window.addEventListener("scroll", update, { passive: true });
}

/* --------------------------------------------------------------------------
   14. Command Palette (Ctrl+K)
   -------------------------------------------------------------------------- */
function initCommandPalette() {
  const palette = document.getElementById("commandPalette");
  const triggerBtn = document.getElementById("cmdPaletteBtn");
  const searchInput = document.getElementById("cmdSearchInput");
  const listEl = document.getElementById("cmdList");
  if (!palette || !searchInput || !listEl) return;

  const commands = [
    { label: "Jump to Home", hint: "#home", action: () => scrollToSection("#home") },
    { label: "Jump to About & Strengths", hint: "#about", action: () => scrollToSection("#about") },
    { label: "Jump to Technologies & Skills", hint: "#skills", action: () => scrollToSection("#skills") },
    { label: "Jump to Featured Projects", hint: "#projects", action: () => scrollToSection("#projects") },
    { label: "Jump to Research & Published Work", hint: "#research", action: () => scrollToSection("#research") },
    { label: "Jump to Education", hint: "#education", action: () => scrollToSection("#education") },
    { label: "Jump to Contact", hint: "#contact", action: () => scrollToSection("#contact") },
    { label: "Toggle Dark / Light Mode", hint: "Theme", action: () => window.__togglePortfolioTheme?.() },
    { label: "Open Ask Mahi's AI", hint: "AI Chat", action: () => window.__openAiChat?.() },
    { label: "Open GitHub", hint: "External", action: () => window.open("https://github.com/mahizhavarthinir/my-portfolio", "_blank", "noopener") },
    { label: "Open LinkedIn", hint: "External", action: () => window.open("https://linkedin.com/in/mahizhavarthini-ramanathan-6371a23a7", "_blank", "noopener") },
    { label: "Download Resume PDF", hint: "PDF", action: () => {
      const a = document.createElement("a");
      a.href = "/resume/download";
      a.download = "Mahizhavarthinir_Resume.pdf";
      document.body.appendChild(a);
      a.click();
      a.remove();
    } },
  ];

  let activeIdx = 0;

  function scrollToSection(id) {
    document.querySelector(id)?.scrollIntoView({ behavior: REDUCED_MOTION ? "auto" : "smooth" });
  }

  const openPalette = () => {
    palette.removeAttribute("hidden");
    searchInput.value = "";
    renderList("");
    searchInput.focus();
  };

  const closePalette = () => palette.setAttribute("hidden", "");

  const renderList = (query) => {
    const q = query.trim().toLowerCase();
    const filtered = commands.filter((c) => c.label.toLowerCase().includes(q) || c.hint.toLowerCase().includes(q));
    activeIdx = 0;
    listEl.innerHTML = "";

    filtered.forEach((cmd, idx) => {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `cmd-item${idx === 0 ? " is-selected" : ""}`;
      btn.innerHTML = `<span>${cmd.label}</span><span>${cmd.hint}</span>`;
      btn.addEventListener("click", () => {
        closePalette();
        cmd.action();
      });
      li.appendChild(btn);
      listEl.appendChild(li);
    });
  };

  triggerBtn?.addEventListener("click", openPalette);

  document.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      if (palette.hasAttribute("hidden")) openPalette();
      else closePalette();
    } else if (event.key === "Escape" && !palette.hasAttribute("hidden")) {
      closePalette();
    }
  });

  searchInput.addEventListener("input", () => renderList(searchInput.value));
  searchInput.addEventListener("keydown", (event) => {
    const items = listEl.querySelectorAll(".cmd-item");
    if (!items.length) return;
    if (event.key === "ArrowDown") {
      event.preventDefault();
      activeIdx = (activeIdx + 1) % items.length;
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      activeIdx = (activeIdx - 1 + items.length) % items.length;
    } else if (event.key === "Enter") {
      event.preventDefault();
      items[activeIdx]?.click();
      return;
    } else {
      return;
    }
    items.forEach((el, i) => el.classList.toggle("is-selected", i === activeIdx));
  });

  palette.addEventListener("click", (event) => {
    if (event.target === palette) closePalette();
  });
}

/* --------------------------------------------------------------------------
   16. Contact Form -> Fetch POST /contact
   -------------------------------------------------------------------------- */
function initContactForm() {
  const form = document.getElementById("contactForm");
  if (!form) return;

  const submitBtn = document.getElementById("submitBtn");
  const btnLabel = submitBtn?.querySelector(".btn-label");
  const btnSpinner = submitBtn?.querySelector(".btn-spinner");
  const statusEl = document.getElementById("formStatus");
  const successAnim = document.getElementById("contactSuccessAnim");
  const successText = document.getElementById("contactSuccessText");
  const csrfMeta = document.querySelector('meta[name="csrf-token"]');

  const fields = {
    name: document.getElementById("name"),
    email: document.getElementById("email"),
    company: document.getElementById("company"),
    message: document.getElementById("message"),
  };

  const setFieldError = (fieldName, message) => {
    const input = fields[fieldName];
    const errorEl = document.getElementById(`error-${fieldName}`);
    if (input) {
      input.classList.toggle("is-invalid", Boolean(message));
      input.setAttribute("aria-invalid", message ? "true" : "false");
    }
    if (errorEl) errorEl.textContent = message || "";
  };

  const clearAllErrors = () => Object.keys(fields).forEach((k) => setFieldError(k, ""));

  const showErrorBanner = (message) => {
    if (successAnim) successAnim.hidden = true;
    if (!statusEl) return;
    statusEl.className = "form-status is-error";
    statusEl.textContent = message;
    statusEl.hidden = false;
  };

  const showSuccessAnimation = (message) => {
    if (statusEl) statusEl.hidden = true;
    if (successAnim && successText) {
      successText.textContent = message;
      successAnim.hidden = false;
    }
  };

  const setLoading = (isLoading) => {
    if (!submitBtn) return;
    submitBtn.disabled = isLoading;
    if (btnLabel) btnLabel.textContent = isLoading ? "Sending..." : "Send Message";
    if (btnSpinner) btnSpinner.hidden = !isLoading;
  };

  const validateClient = () => {
    const values = {
      name: (fields.name?.value || "").trim(),
      email: (fields.email?.value || "").trim(),
      company: (fields.company?.value || "").trim(),
      message: (fields.message?.value || "").trim(),
    };
    const errors = {};
    if (!values.name || values.name.length < 2) errors.name = "Please enter your name (min 2 chars).";
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(values.email)) errors.email = "Please enter a valid email address.";
    if (values.company.length > 150) errors.company = "Company name must be 150 characters or fewer.";
    if (!values.message || values.message.length < 10) errors.message = "Message must be at least 10 characters.";
    return { values, errors };
  };

  Object.entries(fields).forEach(([key, input]) => {
    input?.addEventListener("input", () => {
      if (input.classList.contains("is-invalid")) setFieldError(key, "");
    });
  });

  let isSubmitting = false;
  let lastSubmittedFingerprint = "";

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (isSubmitting) return;

    clearAllErrors();
    if (statusEl) statusEl.hidden = true;
    if (successAnim) successAnim.hidden = true;

    const { values, errors } = validateClient();
    if (Object.keys(errors).length > 0) {
      Object.entries(errors).forEach(([f, msg]) => setFieldError(f, msg));
      showErrorBanner("Please fix the highlighted fields before submitting.");
      return;
    }

    const fingerprint = `${values.email.toLowerCase()}|${values.company.toLowerCase()}|${values.message.toLowerCase()}`;
    if (fingerprint === lastSubmittedFingerprint) {
      showErrorBanner("This message was already submitted. Please edit your message before sending again.");
      return;
    }

    const honeypot = document.getElementById("website")?.value || "";
    const csrfToken = csrfMeta?.getAttribute("content") || form.querySelector('input[name="csrf_token"]')?.value || "";

    isSubmitting = true;
    setLoading(true);
    try {
      const response = await fetch(form.action, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
          Accept: "application/json",
        },
        body: JSON.stringify({ ...values, website: honeypot }),
      });

      const result = await response.json().catch(() => ({}));
      if (!response.ok || !result.success) {
        if (result.errors) {
          Object.entries(result.errors).forEach(([f, msg]) => setFieldError(f, msg));
        }
        showErrorBanner(result.message || "Unable to send your message. Please try again.");
        return;
      }

      lastSubmittedFingerprint = fingerprint;
      form.reset();
      showSuccessAnimation(result.message || "Message sent!");
    } catch {
      showErrorBanner("Network error while contacting the server. Please try again.");
    } finally {
      isSubmitting = false;
      setLoading(false);
    }
  });
}

/* --------------------------------------------------------------------------
   17. Floating "Ask Mahi's AI" Chat Widget (/api/chat)
   -------------------------------------------------------------------------- */
function initAiChatWidget() {
  const toggleBtn = document.getElementById("aiChatToggle");
  const panel = document.getElementById("aiChatPanel");
  const closeBtn = document.getElementById("aiChatClose");
  const form = document.getElementById("aiChatForm");
  const input = document.getElementById("aiChatInput");
  const messagesEl = document.getElementById("aiChatMessages");
  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute("content") || "";

  if (!toggleBtn || !panel || !form || !input || !messagesEl) return;

  const openChat = () => {
    panel.removeAttribute("hidden");
    toggleBtn.setAttribute("aria-expanded", "true");
    input.focus();
  };

  const closeChat = () => {
    panel.setAttribute("hidden", "");
    toggleBtn.setAttribute("aria-expanded", "false");
  };

  window.__openAiChat = openChat;

  toggleBtn.addEventListener("click", () => {
    if (panel.hasAttribute("hidden")) openChat();
    else closeChat();
  });
  closeBtn?.addEventListener("click", closeChat);

  const appendBubble = (text, role) => {
    const div = document.createElement("div");
    div.className = `ai-msg ${role === "user" ? "ai-msg-user" : "ai-msg-bot"}`;
    div.textContent = text;
    messagesEl.appendChild(div);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return div;
  };

  const appendTyping = () => {
    const div = document.createElement("div");
    div.className = "ai-msg ai-msg-bot";
    div.innerHTML = `<div class="typing-dots" aria-label="AI is typing"><span></span><span></span><span></span></div>`;
    messagesEl.appendChild(div);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return div;
  };

  const askAssistant = async (question) => {
    const clean = question.trim();
    if (!clean) return;

    appendBubble(clean, "user");
    const typingEl = appendTyping();

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
          Accept: "application/json",
        },
        body: JSON.stringify({ message: clean }),
      });

      const data = await response.json().catch(() => ({}));
      window.setTimeout(() => {
        typingEl.remove();
        appendBubble(data.reply || "I can tell you about my projects, skills, education or research.", "bot");
      }, REDUCED_MOTION ? 0 : 350);
    } catch {
      typingEl.remove();
      appendBubble("Network error contacting Mahi's AI assistant.", "bot");
    }
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const q = input.value;
    input.value = "";
    askAssistant(q);
  });

  document.querySelectorAll(".quick-prompt-btn[data-prompt]").forEach((btn) => {
    btn.addEventListener("click", () => askAssistant(btn.dataset.prompt || ""));
  });
}

/* --------------------------------------------------------------------------
   15. Hero Intro Silent Video Reveal & Reduced-Motion Fallback
   -------------------------------------------------------------------------- */
function initHeroIntroVideo() {
  const video = document.getElementById("heroIntroVideo");
  if (!video) return;

  video.muted = true;
  video.defaultMuted = true;

  if (REDUCED_MOTION) {
    video.pause();
    video.classList.remove("is-ready");
    return;
  }

  const showVideo = () => video.classList.add("is-ready");
  const fallbackToPoster = () => video.classList.remove("is-ready");

  if (video.readyState >= 2) {
    showVideo();
  } else {
    video.addEventListener("loadeddata", showVideo, { once: true });
    video.addEventListener("canplay", showVideo, { once: true });
  }

  video.addEventListener("error", fallbackToPoster);
  video.querySelector("source")?.addEventListener("error", fallbackToPoster);

  const playPromise = video.play?.();
  if (playPromise && typeof playPromise.catch === "function") {
    playPromise.catch(() => {
      // Keep static poster visible if autoplay is restricted by browser policy
    });
  }
}

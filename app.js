/**
 * DIGVIJAY SATAPPA PANKAR - PORTFOLIO INTERACTION ENGINE (app.js)
 * Theme Switching, Filters, Search, Modals, Stats, & Clipboard Management
 */

// Project Technical Specifications Database
const projectSpecs = {
  'webtoapp-studio': {
    title: 'WebToApp Studio',
    category: 'Desktop .EXE Tool (Windows)',
    version: 'Windows app • build required',
    license: 'MIT Open Source',
    github: 'https://github.com/digvijaypankar/WebToApp-Studio',
    download: 'https://github.com/digvijaypankar/WebToApp-Studio/releases',
    downloadLabel: 'Releases (no .exe yet)',
    summary: 'Desktop tool to package any responsive website into a native Android APK (and optional iOS Xcode project). Handles environment setup, Capacitor scaffolding, icon generation, and Gradle builds in one window.',
    highlights: [
      'Automatic environment bootstrapper for Node.js, npm, Java JDK 17 (via winget), and Android Command-Line Tools in C:\\Android',
      'Simple Paste URL -> Preview -> Build & Download APK workflow with auto-populated Package ID',
      'Pre-wired WebRTC camera (getUserMedia), file upload capture, and QR/barcode scanner runtime permissions',
      'Responsive tablet and foldable support plus built-in offline retry fallback screen',
      'Pillow-based batch icon generator for all Android mipmap densities and iOS AppIcon sets'
    ],
    techStack: ['Python 3', 'Tkinter / ttk', 'Capacitor', 'Android SDK', 'Gradle', 'Java JDK 17', 'Pillow', 'PyInstaller'],
    buildCmd: 'pyinstaller --noconfirm --clean --onefile --windowed --name "WebToAppBuilder" --collect-all PIL main.py'
  },
  'boost-ram': {
    title: 'Boost & RAM Free Software',
    category: 'Desktop .EXE Tool (Windows)',
    version: 'Windows app • build required',
    license: 'Open Source',
    github: 'https://github.com/digvijaypankar/Free-RAM',
    download: 'https://github.com/digvijaypankar/Free-RAM/releases',
    downloadLabel: 'Releases (no .exe yet)',
    summary: 'Windows PC optimizer inspired by Microsoft PC Manager. Uses native Win32 ctypes calls to trim process working sets and purge standby RAM without third-party kernel drivers.',
    highlights: [
      'Working set trimming via psapi.EmptyWorkingSet and kernel32.SetProcessWorkingSetSize(-1, -1)',
      'Standby RAM purge using ntdll.NtSetSystemInformation (MemoryPurgeStandbyList = 4) when running as Administrator',
      'Skips critical Windows system processes (System, csrss.exe, smss.exe, lsass.exe, wininit.exe, etc.)',
      'Auto-boost monitor polling every 3s at >75% RAM with a 60-second cooldown',
      'Deep disk cleanup for %TEMP%, C:\\Windows\\Temp, Prefetch, Thumbnail Cache, and Crash Dumps',
      'CustomTkinter UI with Local Disk (C:) gauge, pystray system tray icon, and Windows startup toggle'
    ],
    techStack: ['Python 3', 'ctypes (Win32 API)', 'psapi.dll', 'advapi32.dll', 'ntdll.dll', 'CustomTkinter', 'pystray', 'PyInstaller'],
    buildCmd: 'pyinstaller WindowsPCOptimizer.spec --noconfirm --clean'
  },
  'autobackup-hub': {
    title: 'AutoBackup Copier',
    category: 'Desktop .EXE Tool (Windows)',
    version: 'Windows app • build required',
    license: 'Hardware-Locked Commercial',
    github: 'https://github.com/digvijaypankar/AutoBackupSoftware',
    download: 'https://github.com/digvijaypankar/AutoBackupSoftware/releases',
    downloadLabel: 'Releases (no .exe yet)',
    summary: 'Windows backup utility for manual and scheduled copies, with file and date filters, folder or ZIP output, optional retention cleanup, and local run logs.',
    highlights: [
      'Run a backup manually or use a saved Windows Task Scheduler schedule',
      'Filter files by extension and modification date, or include all matching files',
      'Keep the folder structure or create ZIP archives, with optional retention cleanup',
      'Store backup settings and run logs locally alongside the application'
    ],
    techStack: ['Python 3', 'Tkinter', 'Windows Task Scheduler', 'ZIP', 'PyInstaller'],
    buildCmd: 'pyinstaller AutoBackupCopier.spec --noconfirm --clean'
  },
  'date-changer': {
    title: 'Date Changer Utility',
    category: 'Desktop .EXE Tool (Windows)',
    version: 'Windows app • build required',
    license: 'MIT Open Source',
    github: 'https://github.com/digvijaypankar/Date-Changer-Utility',
    download: 'https://github.com/digvijaypankar/Date-Changer-Utility/releases',
    downloadLabel: 'Releases (no .exe yet)',
    summary: 'A small Windows desktop utility to inspect a file or folder and selectively update its Created, Modified, and Accessed timestamps with a before/after preview.',
    highlights: [
      'Preview current and target values for all three timestamps before applying changes',
      'Update selected timestamp fields while leaving unchecked fields untouched',
      'Inspect one file or folder at a time; folder contents are not changed recursively',
      'Uses the Windows file handle API and reports permission or sharing errors'
    ],
    techStack: ['Python 3', 'Tkinter', 'ctypes / Win32 API', 'Windows timestamps', 'PyInstaller'],
    buildCmd: 'pyinstaller --noconfirm --clean --onefile --windowed --name DateChangerUtility --add-data "config.json;." main.py'
  },
  'sticker-printer': {
    title: 'Sticker Printing Software',
    category: 'Desktop .EXE Tool (Windows)',
    version: 'Windows app • build required',
    license: 'Enterprise Tool',
    github: 'https://github.com/digvijaypankar/StickerPrintingSoftware',
    download: 'https://github.com/digvijaypankar/StickerPrintingSoftware/releases',
    downloadLabel: 'Releases (no .exe yet)',
    summary: 'Warehouse dispatch sticker and barcode label printer for manufacturing lines. Connects to MS SQL Server stored procedures or Excel sheets, renders Code 128 barcodes with a live 203 DPI preview, and prints via Windows GDI or ReportLab PDF.',
    highlights: [
      'Dual data source: live MS SQL Server stored procedure (usp_GetRecentDirectSaleInvoices) via pyodbc and Excel (.xlsx) import',
      'Interactive data table with row checkboxes, search filter, and portable db_config.json settings dialog',
      'Code 128 barcode generation encoding Item Code or Invoice Number across standard thermal label sizes',
      'Live 203 DPI preview canvas with batch pagination before printing',
      'Direct Windows GDI thermal printing (win32ui / win32print) plus multi-page ReportLab PDF export'
    ],
    techStack: ['Python 3', 'MS SQL Server (pyodbc)', 'pandas', 'openpyxl', 'python-barcode', 'Pillow', 'ReportLab', 'win32print', 'CustomTkinter'],
    buildCmd: 'pyinstaller StickerPrintingSoftware.spec --noconfirm --clean'
  },
  'face-attendance': {
    title: 'Face Detection Attendance System',
    category: 'Computer Vision & SQL Server',
    version: 'OpenCV LBPH + SQL',
    license: 'Open Source',
    github: 'https://github.com/digvijaypankar/FaceDetection-Attendance',
    download: 'https://github.com/digvijaypankar/FaceDetection-Attendance/releases',
    downloadLabel: 'Releases (no .exe yet)',
    summary: 'Real-time face detection and recognition attendance logger using Python, OpenCV (Haar Cascades & LBPH recognizer), and MS SQL Server (FaceAttendanceDB via pyodbc).',
    highlights: [
      'Dataset capture script (capture_dataset.py) and LBPH model trainer (trainer.yml + labels.json)',
      'Real-time webcam face detection using OpenCV Haar-Cascade classifiers',
      'Direct MS SQL Server attendance logging via pyodbc (FaceAttendanceDB)',
      'Duplicate check preventing multiple attendance entries on the same calendar date'
    ],
    techStack: ['Python 3', 'OpenCV (cv2)', 'LBPH Recognizer', 'MS SQL Server (pyodbc)', 'NumPy'],
    buildCmd: 'python Face.py'
  },
  'home-automation': {
    title: 'Home Automation via Arduino & Bluetooth',
    category: 'Hardware, Embedded & IoT',
    version: 'Arduino Uno Sketch',
    license: 'Open Source Hardware',
    github: 'https://github.com/digvijaypankar/Home-Automation-Bluetooth',
    download: 'https://github.com/digvijaypankar/Home-Automation-Bluetooth/blob/main/README.md',
    downloadLabel: 'Wiring & Protocol',
    summary: 'Arduino Uno + HC-05 Bluetooth relay control system with a 4-channel relay board and 9600-baud serial protocol. Relay outputs start off after every reset.',
    highlights: [
      'Arduino Uno (ATmega328P) C/C++ sketch using SoftwareSerial on pins 10/11 at 9600 baud',
      '4-channel relay control with configurable Active-LOW / Active-HIGH logic',
      'Relay outputs initialize to off after reset or power loss',
      'Single-character serial command protocol (1-4 ON, A-D OFF, 9/0 Master ON/OFF, ? Status)'
    ],
    techStack: ['Arduino (C/C++)', 'ATmega328P', 'HC-05 Bluetooth', 'SoftwareSerial', '4-Ch Relay'],
    buildCmd: 'arduino-cli compile --fqbn arduino:avr:uno .'
  }
};

// Initialize Application DOM Events
document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initNavbar();
  initTypingEffect();
  initProjectsFilter();
  initSearch();
  initStatsCounter();
  initContactForm();
  updateFooterYear();
});

// Theme Management (Dark / Light Mode)
function initTheme() {
  const themeToggle = document.getElementById('themeToggle');
  const themeIcon = document.getElementById('themeIcon');
  const html = document.documentElement;

  // Retrieve saved preference or default to dark
  const savedTheme = localStorage.getItem('portfolio-theme') || 'dark';
  html.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme, themeIcon);

  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const currentTheme = html.getAttribute('data-theme') || 'dark';
      const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
      html.setAttribute('data-theme', newTheme);
      localStorage.setItem('portfolio-theme', newTheme);
      updateThemeIcon(newTheme, themeIcon);
      showToast(`Switched to ${newTheme === 'dark' ? 'Dark' : 'Light'} Mode`);
    });
  }
}

function updateThemeIcon(theme, iconEl) {
  if (!iconEl) return;
  if (theme === 'light') {
    iconEl.className = 'fa-solid fa-moon';
  } else {
    iconEl.className = 'fa-solid fa-sun';
  }
}

// Mobile Navbar Toggle
function initNavbar() {
  const menuToggle = document.getElementById('menuToggle');
  const navLinks = document.getElementById('navLinks');
  
  if (menuToggle && navLinks) {
    menuToggle.addEventListener('click', () => {
      navLinks.classList.toggle('open');
      const icon = menuToggle.querySelector('i');
      if (navLinks.classList.contains('open')) {
        icon.classList.remove('fa-bars');
        icon.classList.add('fa-xmark');
      } else {
        icon.classList.remove('fa-xmark');
        icon.classList.add('fa-bars');
      }
    });

    // Close mobile nav when clicking a link
    navLinks.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        navLinks.classList.remove('open');
        const icon = menuToggle.querySelector('i');
        icon.classList.remove('fa-xmark');
        icon.classList.add('fa-bars');
      });
    });
  }
}

// Typing Text Effect in Hero
function initTypingEffect() {
  const words = [
    'Full-Stack Software Developer @ Compserv',
    'Enterprise ERP Architect (Inward, Outward, Scrap, Foundry WIP)',
    'MS SQL Server Performance Tuning & Stored Procedures',
    'Windows Systems & Win32 Desktop Engineer'
  ];
  let wordIndex = 0;
  let charIndex = 0;
  let isDeleting = false;
  const typingEl = document.getElementById('typingText');

  if (!typingEl) return;

  function type() {
    const currentWord = words[wordIndex];
    if (isDeleting) {
      typingEl.textContent = currentWord.substring(0, charIndex - 1);
      charIndex--;
    } else {
      typingEl.textContent = currentWord.substring(0, charIndex + 1);
      charIndex++;
    }

    let typeSpeed = isDeleting ? 30 : 65;

    if (!isDeleting && charIndex === currentWord.length) {
      typeSpeed = 2200; // Pause at end of sentence
      isDeleting = true;
    } else if (isDeleting && charIndex === 0) {
      isDeleting = false;
      wordIndex = (wordIndex + 1) % words.length;
      typeSpeed = 400; // Pause before typing next sentence
    }

    setTimeout(type, typeSpeed);
  }

  type();
}

// Projects Filter Tabs
function initProjectsFilter() {
  const filterBtns = document.querySelectorAll('.filter-btn');

  filterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      filterBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');

      const filterValue = btn.getAttribute('data-filter');
      applyFilterAndSearch(filterValue, document.getElementById('projectSearch')?.value || '');
    });
  });
}

// Search Filter
function initSearch() {
  const searchInput = document.getElementById('projectSearch');
  if (!searchInput) return;

  searchInput.addEventListener('input', (e) => {
    const activeBtn = document.querySelector('.filter-btn.active');
    const filterValue = activeBtn ? activeBtn.getAttribute('data-filter') : 'all';
    applyFilterAndSearch(filterValue, e.target.value.toLowerCase().trim());
  });
}

function applyFilterAndSearch(filterCategory, searchQuery) {
  const projectCards = document.querySelectorAll('.project-card');

  projectCards.forEach(card => {
    const cardCategory = card.getAttribute('data-category');
    const cardKeywords = card.getAttribute('data-keywords') || '';
    const cardText = card.textContent.toLowerCase();

    const matchesCategory = (filterCategory === 'all' || cardCategory === filterCategory);
    const matchesSearch = !searchQuery || cardKeywords.includes(searchQuery) || cardText.includes(searchQuery);

    if (matchesCategory && matchesSearch) {
      card.style.display = 'flex';
      card.style.animation = 'fadeIn 0.3s ease forwards';
    } else {
      card.style.display = 'none';
    }
  });
}

// Animated Numbers for Stats
function initStatsCounter() {
  const statNumbers = document.querySelectorAll('.stat-number');
  let animated = false;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting && !animated) {
        animated = true;
        statNumbers.forEach(num => {
          const target = parseInt(num.getAttribute('data-target'), 10);
          if (isNaN(target)) return;

          let current = 0;
          const duration = 1400;
          const stepTime = 30;
          const totalSteps = duration / stepTime;
          const increment = target / totalSteps;

          const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
              current = target;
              clearInterval(timer);
              if (target === 2 || target === 9) {
                num.textContent = target + '+';
              } else if (target === 100) {
                num.textContent = '100%';
              } else {
                num.textContent = target;
              }
            } else {
              num.textContent = Math.floor(current);
            }
          }, stepTime);
        });
      }
    });
  }, { threshold: 0.5 });

  const statsSection = document.querySelector('.hero-stats-grid');
  if (statsSection) observer.observe(statsSection);
}

// Modal View Handler
window.openProjectModal = function(projectId) {
  const modal = document.getElementById('projectModal');
  const modalBody = document.getElementById('modalBody');
  const spec = projectSpecs[projectId];

  if (!modal || !modalBody || !spec) return;

  const highlightsHtml = spec.highlights.map(h => `<li><i class="fa-solid fa-check"></i> <span>${h}</span></li>`).join('');
  const tagsHtml = spec.techStack.map(t => `<span class="tech-pill">${t}</span>`).join(' ');

  modalBody.innerHTML = `
    <div class="card-top">
      <div class="category-badge badge-windows">${spec.category}</div>
      <span class="version-tag">${spec.version}</span>
    </div>
    <h2>${spec.title}</h2>
    <p class="modal-summary" style="margin-top: 0.5rem; color: var(--text-muted); font-size: 0.95rem;">${spec.summary}</p>

    <div class="modal-meta-grid">
      <div class="modal-meta-item">
        <label>Architecture</label>
        <span>Win32 / Modular</span>
      </div>
      <div class="modal-meta-item">
        <label>License</label>
        <span>${spec.license}</span>
      </div>
      <div class="modal-meta-item">
        <label>Binary Type</label>
        <span>Standalone / GUI</span>
      </div>
    </div>

    <div class="spec-block">
      <h4><i class="fa-solid fa-microchip"></i> Key Architectural Highlights</h4>
      <ul>${highlightsHtml}</ul>
    </div>

    <div class="spec-block">
      <h4><i class="fa-solid fa-terminal"></i> Production PyInstaller Build Command</h4>
      <div class="code-terminal"><code>${spec.buildCmd}</code></div>
    </div>

    <div class="spec-block">
      <h4><i class="fa-solid fa-code"></i> Technologies &amp; Libraries</h4>
      <div class="tech-stack-row">${tagsHtml}</div>
    </div>

    <div class="project-actions" style="margin-top: 1.5rem;">
      <a href="${spec.github}" target="_blank" rel="noopener noreferrer" class="btn btn-outline">
        <i class="fa-brands fa-github"></i> GitHub Repository
      </a>
      <a href="${spec.download}" class="btn btn-primary">
        <i class="fa-solid fa-arrow-up-right-from-square"></i> ${spec.downloadLabel}
      </a>
    </div>
  `;

  modal.classList.add('active');
  document.body.style.overflow = 'hidden';
};

window.closeProjectModal = function() {
  const modal = document.getElementById('projectModal');
  if (modal) {
    modal.classList.remove('active');
    document.body.style.overflow = 'auto';
  }
};

// Close modal on escape key or clicking backdrop
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeProjectModal();
});

document.getElementById('projectModal')?.addEventListener('click', (e) => {
  if (e.target.id === 'projectModal') closeProjectModal();
});

// Copy to Clipboard Utility
window.copyToClipboard = function(text, btnElement) {
  navigator.clipboard.writeText(text).then(() => {
    showToast(`Copied "${text}" to clipboard!`);
    const icon = btnElement.querySelector('i');
    if (icon) {
      icon.className = 'fa-solid fa-check text-emerald';
      setTimeout(() => {
        icon.className = 'fa-regular fa-copy';
      }, 2000);
    }
  }).catch(() => {
    showToast('Failed to copy to clipboard.');
  });
};

// Toast Notification
function showToast(message) {
  const toast = document.getElementById('toast');
  if (!toast) return;

  toast.innerHTML = `<i class="fa-solid fa-circle-check text-emerald"></i> <span>${message}</span>`;
  toast.classList.add('show');

  setTimeout(() => {
    toast.classList.remove('show');
  }, 3000);
}

// Contact Form Handler
function initContactForm() {
  const form = document.getElementById('contactForm');
  if (!form) return;

  window.handleFormSubmit = function(event) {
    event.preventDefault();
    const name = document.getElementById('name').value;
    const email = document.getElementById('email').value;
    const subject = document.getElementById('subject').value;
    const message = document.getElementById('message').value;
    const feedback = document.getElementById('formFeedback');

    const mailtoUrl = `mailto:digvijaypankar73@gmail.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent("From: " + name + " (" + email + ")\n\n" + message)}`;
    
    feedback.className = 'form-feedback success';
    feedback.innerHTML = `✓ Thank you, <strong>${name}</strong>! Your email client will now launch addressed to <code>digvijaypankar73@gmail.com</code>.`;

    setTimeout(() => {
      window.location.href = mailtoUrl;
    }, 800);
  };
}

// Footer Year
function updateFooterYear() {
  const yearEl = document.getElementById('currentYear');
  if (yearEl) {
    yearEl.textContent = new Date().getFullYear();
  }
}

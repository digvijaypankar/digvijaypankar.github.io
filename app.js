/**
 * DIGVIJAY SATAPPA PANKAR - PORTFOLIO INTERACTION ENGINE (app.js)
 * Theme Switching, Filters, Search, Modals, Stats, & Clipboard Management
 */

// Project Technical Specifications Database
const projectSpecs = {
  'boost-ram': {
    title: 'Boost & RAM Free Software',
    category: 'Desktop .EXE Tool (Windows)',
    version: 'v1.2.0 Standalone Executable',
    license: 'Enterprise Open Architecture',
    github: 'https://github.com/digvijaypankar/Boost-RAM-Optimizer',
    download: 'https://github.com/digvijaypankar/Boost-RAM-Optimizer/releases/latest',
    summary: 'A clean, zero-unsafe-driver Windows PC Optimizer modeled after Microsoft PC Manager. Employs native Win32/Ctypes memory trimming and NTDLL standby cache purging to reclaim inactive RAM without third-party kernel drivers. Features a single-instance Win32 mutex and pystray tray controls.',
    highlights: [
      'Single-Instance Mutex enforcement via win32event.CreateMutex bringing existing window forward',
      'Native Working Set Trimming via psapi.EmptyWorkingSet / kernel32.SetProcessWorkingSetSize(-1, -1)',
      'Standby RAM Cache Purge using ntdll.NtSetSystemInformation (MemoryPurgeStandbyList = 4) with privilege elevation (SeProfileSingleProcessPrivilege, SeIncreaseQuotaPrivilege)',
      'Auto-Boost Trigger polling every 3s at >75% RAM with 60-second anti-thrashing cooldown',
      'Deep Disk Cleanup for %TEMP%, C:\\Windows\\Temp, Prefetch, Thumbnails, and Crash Dumps with locked-file bypass',
      'CustomTkinter Dark Theme GUI with live C: drive storage gauge & pystray system tray daemon with live RAM % tooltip'
    ],
    techStack: ['Python 3 (32/64-bit)', 'ctypes (Win32 API)', 'win32event', 'psapi.dll', 'advapi32.dll', 'ntdll.dll', 'CustomTkinter', 'pystray', 'PyInstaller'],
    buildCmd: 'pyinstaller --noconfirm --onefile --windowed --uac-admin --name "BoostRAMOptimizer" main.py'
  },
  'autobackup-hub': {
    title: 'AutoBackup Copier & Central License Hub',
    category: 'Desktop .EXE + Enterprise SaaS Hub',
    version: 'v2.1.0 Client + Central Portal',
    license: 'Hardware-Locked Commercial',
    github: 'https://github.com/digvijaypankar/AutoBackup-Copier',
    download: 'https://github.com/digvijaypankar/AutoBackup-Copier/releases/latest',
    summary: 'Automated 24-hour delta backup client paired with an online Flask/SQLite licensing server. Enforces hardware-locked HMAC-SHA256 licenses with 72-hour offline grace, remote killswitches, multi-folder sync, and automated bank SMS payment reconciliation for UPI.',
    highlights: [
      'Multi-folder pair delta synchronization comparing file timestamps and byte sizes with retry on locked files',
      'Hardware ID generation hashing Motherboard UUID, CPU ID, and Volume Serial Number',
      'HMAC-SHA256 signature verification preventing key tampering with encrypted 72-hr offline grace token',
      'Remote telemetry & instant killswitch revocation synced with central PythonAnywhere portal',
      'Automated bank SMS parser extracting UPI UTR reference numbers and amounts for zero-friction approvals',
      'Rotating local logs and optional SHA-256 integrity verification'
    ],
    techStack: ['Python 3', 'Flask', 'SQLite3', 'HMAC-SHA256', 'hashlib', 'requests', 'CustomTkinter', 'PythonAnywhere WSGI', 'PyInstaller'],
    buildCmd: 'pyinstaller --noconfirm --onefile --windowed --name "AutoBackupCopier" client/main.py'
  },
  'date-changer': {
    title: 'Date Changer Utility',
    category: 'Desktop .EXE Tool (Windows)',
    version: 'v1.1.0 Standalone Executable',
    license: 'MIT Open Source',
    github: 'https://github.com/digvijaypankar/Date-Changer-Utility',
    download: 'https://github.com/digvijaypankar/Date-Changer-Utility/releases/latest',
    summary: 'Precision Windows file & directory timestamp modifier. Allows batch inspection and granular updating of Created, Modified, and Accessed timestamps via win32file.SetFileTime with read-only attribute bypass and a guarded system clock adjustment mode.',
    highlights: [
      'Native Windows API win32file.CreateFile with FILE_WRITE_ATTRIBUTES + FILE_FLAG_BACKUP_SEMANTICS',
      'Granular control to update Created (ctime), Modified (mtime), or Accessed (atime) individually or in bulk',
      'Temporary read-only attribute bypass and automatic restoration after timestamp write',
      'Presets: "Touch Now", "Match Modified to Created", "Match Created to Modified", "Offset (+/- N Days)", and custom date picker',
      'Recursive subfolder traversal with safety exception handling for read-only and locked files',
      'Guarded system clock adjustment tab with explicit double-confirmation modal warning'
    ],
    techStack: ['Python 3', 'pywin32', 'win32file', 'CustomTkinter', 'NTFS Timestamps', 'datetime', 'PyInstaller'],
    buildCmd: 'pyinstaller --noconfirm --onefile --windowed --name "DateChangerUtility" main.py'
  },
  'sticker-printer': {
    title: 'Sticker Printing Software',
    category: 'Industrial Desktop .EXE Tool',
    version: 'v2.0.0 Production Tool',
    license: 'Enterprise Proprietary',
    github: 'https://github.com/digvijaypankar/Sticker-Printing-Software',
    download: 'https://github.com/digvijaypankar/Sticker-Printing-Software/releases/latest',
    summary: 'High-density box label and barcode printing desktop software for warehouse shipping and manufacturing dispatch. Connects directly to MS SQL Server stored procedures or Excel workbooks with win32print GDI spooling.',
    highlights: [
      'Dual data ingestion: Direct MS SQL Server stored procedure query (EXEC Sel_GetBoxStickerData) via pyodbc AND Excel (.xlsx/.xls)',
      'High-resolution Code128 barcode generation with human-readable text and verification check-digits',
      'Standardized box label template: Barcode, Item Code, Item Name (auto-wrapped), Quantity, Box Count (Box 1 of 5), Invoice No, Batch Date',
      'Real-time label visual rendering preview in the GUI before sending to print spooler',
      'Direct silent printing communicating with Windows label printers (TSC, Zebra, thermal printers) via win32print + win32ui'
    ],
    techStack: ['Python 3', 'MS SQL Server (pyodbc)', 'pandas', 'openpyxl', 'python-barcode', 'Pillow (PIL)', 'win32print', 'CustomTkinter'],
    buildCmd: 'pyinstaller --noconfirm --onefile --windowed --name "StickerPrinter" main.py'
  },
  'file-copier': {
    title: 'Custom File Copier',
    category: 'Desktop .EXE Utility',
    version: 'v1.0.0 Open Source',
    license: 'MIT',
    github: 'https://github.com/digvijaypankar/Custom-file-copier',
    download: 'https://github.com/digvijaypankar/Custom-file-copier/releases/latest',
    summary: 'Fast multi-threaded file filter and migration utility. Recursively scans enterprise directories to extract and copy files matching custom date ranges and specific file extension filters while preserving source directory structure.',
    highlights: [
      'Filter files by modification or creation date ranges (from date to date)',
      'Whitelist multiple extensions (e.g., .pdf, .docx, .sql, .bak, .xlsx)',
      'Preserve original directory hierarchy at destination root',
      'Multi-threaded progress tracking and checksum verification',
      'Detailed transfer report with skipped/failed item diagnostics'
    ],
    techStack: ['Python 3', 'Tkinter', 'shutil', 'pathlib', 'datetime', 'hashlib', 'PyInstaller'],
    buildCmd: 'pyinstaller --noconfirm --onefile --windowed --name "CustomFileCopier" main.py'
  },
  'inventory-system': {
    title: 'Small Inventory System',
    category: 'Full-Stack Enterprise Web Application',
    version: 'v1.0.0 Production',
    license: 'MIT Open Source',
    github: 'https://github.com/digvijaypankar/Small-Inventory-System',
    download: 'https://digvijaypankar.github.io/Small-Inventory-System',
    summary: 'Lightweight web inventory and stock control system for small and medium enterprises. Handles product cataloging, automated stock alert thresholds, vendor directories, and sales reporting.',
    highlights: [
      'Real-time SKU cataloging with unit price, stock in hand, and reorder levels',
      'Automated visual warning badges when stock falls below critical thresholds',
      'Supplier directory linked to purchase orders and receipt tracking',
      'RESTful endpoints for stock additions, issues, and adjustments',
      'Exportable CSV transaction logs for monthly audits'
    ],
    techStack: ['Python', 'Flask', 'SQLite3', 'HTML5', 'CSS3', 'Bootstrap 5', 'JavaScript', 'Jinja2'],
    buildCmd: 'python -m flask run (or containerized gunicorn)'
  },
  'face-attendance': {
    title: 'Face Detection Attendance System',
    category: 'Computer Vision & AI Desktop Tool',
    version: 'v1.0.0 CV2 Engine',
    license: 'Academic / Open Source',
    github: 'https://github.com/digvijaypankar/Face-Detection-Attendance',
    download: 'https://github.com/digvijaypankar/Face-Detection-Attendance/releases/latest',
    summary: 'Contactless automated attendance recording system utilizing OpenCV face detection and recognition. Automatically clocks in users in real-time and logs clean timestamped attendance sheets in Excel.',
    highlights: [
      'Real-time webcam video stream analysis with Haar-Cascade / LBPH recognizers',
      'Face bounding box tracking and confidence score matching',
      'Automated attendance logging in Excel using Pandas with duplicate prevention logic',
      'Interactive enrollment GUI to capture and train new faces in seconds',
      'Daily attendance summary reports with in/out timestamps'
    ],
    techStack: ['Python 3', 'OpenCV (cv2)', 'Pandas', 'openpyxl', 'Tkinter GUI', 'Numpy'],
    buildCmd: 'pyinstaller --noconfirm --onedir --windowed --name "FaceAttendance" main.py'
  },
  'home-automation': {
    title: 'Home Automation via Arduino & Bluetooth',
    category: 'Hardware, Embedded & IoT',
    version: 'Hardware Prototype & Firmware',
    license: 'Open Source Hardware',
    github: 'https://github.com/digvijaypankar/Arduino-Bluetooth-Home-Automation',
    download: 'https://github.com/digvijaypankar/Arduino-Bluetooth-Home-Automation',
    summary: 'Microcontroller-based IoT smart appliance control system. Connects an Arduino Uno with an HC-05 Bluetooth module and an optocoupler-isolated relay board, controlled wirelessly from a smartphone.',
    highlights: [
      'Arduino Uno ATmega328P microcontroller running optimized C/C++ firmware',
      'HC-05 Bluetooth transceiver module communicating via UART serial protocol at 9600 baud',
      '4-Channel 5V relay module with optocoupler isolation for AC mains safety',
      'Custom Android application UI sending serial command packets (ON/OFF)',
      'Fail-safe state retention: preserves last known relay state upon power restoration'
    ],
    techStack: ['Arduino (C/C++)', 'ATmega328P', 'HC-05 Bluetooth', 'UART Serial Protocol', 'Relay Electronics', 'Android APK'],
    buildCmd: 'arduino-cli compile --fqbn arduino:avr:uno firmware.ino'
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
              if (target === 2 || target === 8) {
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
        <i class="fa-solid fa-download"></i> Direct Download (.EXE / Release)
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

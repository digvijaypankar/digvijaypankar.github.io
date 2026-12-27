/**
 * Portfolio interactions: theme toggle, mobile nav, project filters/search,
 * details modal, clipboard copy, and mailto contact form.
 */

const CONTACT_EMAIL = 'pankardigvijay@gmail.com';

const projectSpecs = {
  'autobackup-hub': {
    title: 'AutoBackup Copier & Central License Hub',
    category: 'Desktop / Windows',
    artifact: 'AutoBackupCopier.exe',
    architecture: 'Python desktop client + Flask/SQLite server',
    license: 'Commercial (hardware-locked)',
    github: 'https://github.com/digvijaypankar/AutoBackupSoftware',
    download: 'https://github.com/digvijaypankar/AutoBackupSoftware/releases',
    downloadLabel: 'Releases',
    summary: 'Windows backup utility for manual and scheduled folder copies, paired with an optional Flask/SQLite licensing server. Covers file/date filters, ZIP output, optional retention cleanup, and run logs.',
    highlights: [
      'Manual runs or scheduled backups through Windows Task Scheduler',
      'Folder-to-folder sync or ZIP archives with extension, date, and retention filters',
      'Optional SHA-256 checks and locked-file retry logic with local rotating logs',
      'Central Flask/SQLite server supporting HMAC-SHA256 machine-locked keys, offline grace tokens, and remote killswitch',
      'UPI payment helper endpoint that parses bank SMS alerts to match UTR/RRN references'
    ],
    techStack: ['Python 3', 'Tkinter', 'Windows Task Scheduler', 'Flask', 'SQLite', 'HMAC-SHA256', 'PyInstaller'],
    commandLabel: 'Build command',
    buildCmd: 'pyinstaller AutoBackupCopier.spec --noconfirm --clean'
  },
  'boost-ram': {
    title: 'Boost & RAM Free Software',
    category: 'Desktop / Windows',
    artifact: 'WindowsPCOptimizer.exe',
    architecture: 'Win32 API via ctypes (no kernel drivers)',
    license: 'Open Source',
    github: 'https://github.com/digvijaypankar/Free-RAM',
    download: 'https://github.com/digvijaypankar/Free-RAM/releases',
    downloadLabel: 'Releases',
    summary: 'Small Windows tray utility for clearing idle memory and temporary files using standard Win32 calls instead of third-party kernel drivers.',
    highlights: [
      'Trims idle process working sets via psapi.EmptyWorkingSet and kernel32.SetProcessWorkingSetSize(-1, -1)',
      'Optional standby RAM purge via ntdll.NtSetSystemInformation when launched as Administrator',
      'Skips critical system processes (System, csrss.exe, smss.exe, lsass.exe, wininit.exe, etc.)',
      'Optional auto-trim when RAM crosses 75%, with a 60-second cooldown',
      'Disk cleanup for %TEMP%, C:\\Windows\\Temp, Prefetch, thumbnail cache, and crash dumps'
    ],
    techStack: ['Python 3', 'ctypes', 'psapi.dll', 'advapi32.dll', 'ntdll.dll', 'CustomTkinter', 'pystray', 'PyInstaller'],
    commandLabel: 'Build command',
    buildCmd: 'pyinstaller WindowsPCOptimizer.spec --noconfirm --clean'
  },
  'webtoapp-studio': {
    title: 'WebToApp Studio',
    category: 'Desktop / Windows',
    artifact: 'WebToAppBuilder.exe',
    architecture: 'Python GUI wrapper around Capacitor & Gradle',
    license: 'MIT License',
    github: 'https://github.com/digvijaypankar/WebToApp-Studio',
    download: 'https://github.com/digvijaypankar/WebToApp-Studio/releases',
    downloadLabel: 'Releases',
    summary: 'Desktop tool that wraps a responsive website URL into an Android APK (and optionally an iOS Xcode project). Handles setup checks, Capacitor scaffolding, icon resizing, and Gradle builds in one window.',
    highlights: [
      'Checks and installs Node.js, npm, JDK 17 (via winget), and Android command-line tools under C:\\Android',
      'Paste URL, preview, and build APK workflow with automatic Package ID generation',
      'Adds WebRTC camera (getUserMedia), file upload, and QR/barcode scanner permissions',
      'Includes an offline fallback screen with retry support',
      'Generates Android mipmap and iOS AppIcon sizes with Pillow'
    ],
    techStack: ['Python 3', 'Tkinter / ttk', 'Capacitor', 'Android SDK', 'Gradle', 'Java JDK 17', 'Pillow', 'PyInstaller'],
    commandLabel: 'Build command',
    buildCmd: 'pyinstaller --noconfirm --clean --onefile --windowed --name "WebToAppBuilder" --collect-all PIL main.py'
  },
  'sticker-printer': {
    title: 'Sticker Printing Software',
    category: 'Desktop / Windows',
    artifact: 'WarehouseStickerPrinter.exe',
    architecture: 'Win32 GDI printing + SQL Server / Excel input',
    license: 'Internal / Enterprise Tool',
    github: 'https://github.com/digvijaypankar/StickerPrintingSoftware',
    download: 'https://github.com/digvijaypankar/StickerPrintingSoftware/releases',
    downloadLabel: 'Releases',
    summary: 'Dispatch label and Code 128 barcode printer built for warehouse staff. Pulls invoice items from SQL Server stored procedures or Excel files, previews labels at 203 DPI, and prints directly through Windows GDI or PDF.',
    highlights: [
      'Reads from MS SQL Server stored procedure (usp_GetRecentDirectSaleInvoices) via pyodbc or from .xlsx files',
      'Searchable item table with row selection checkboxes and a local db_config.json settings dialog',
      'Generates Code 128 barcodes for item codes or invoice numbers across thermal label sizes',
      'Live 203 DPI preview with pagination before sending a batch to the printer',
      'Direct thermal printing via win32print / win32ui plus multi-page PDF export using ReportLab'
    ],
    techStack: ['Python 3', 'MS SQL Server', 'pyodbc', 'pandas', 'openpyxl', 'python-barcode', 'Pillow', 'ReportLab', 'win32print', 'CustomTkinter'],
    commandLabel: 'Build command',
    buildCmd: 'pyinstaller StickerPrintingSoftware.spec --noconfirm --clean'
  },
  'date-changer': {
    title: 'Date Changer Utility',
    category: 'Desktop / Windows',
    artifact: 'DateChangerUtility.exe',
    architecture: 'Single-item NTFS timestamp editor (Win32 API)',
    license: 'MIT License',
    github: 'https://github.com/digvijaypankar/Date-Changer-Utility',
    download: 'https://github.com/digvijaypankar/Date-Changer-Utility/releases',
    downloadLabel: 'Releases',
    summary: 'Small Windows tool for inspecting one file or folder and changing only the Created, Modified, or Accessed timestamps you pick, with a before/after preview.',
    highlights: [
      'Shows current and target values for all three timestamps before applying changes',
      'Updates only checked fields and leaves everything else untouched',
      'Operates on one file or folder at a time without modifying folder contents recursively',
      'Calls the Windows file handle API directly and surfaces permission or sharing errors'
    ],
    techStack: ['Python 3', 'Tkinter', 'ctypes', 'Win32 API', 'PyInstaller'],
    commandLabel: 'Build command',
    buildCmd: 'pyinstaller --noconfirm --clean --onefile --windowed --name DateChangerUtility --add-data "config.json;." main.py'
  },
  'file-copier': {
    title: 'Custom File Copier',
    category: 'Desktop / Windows',
    artifact: 'CustomFileCopier.exe',
    architecture: 'Python file traversal & copy utility',
    license: 'MIT License',
    github: 'https://github.com/digvijaypankar/Custom-file-copier',
    download: 'https://github.com/digvijaypankar/Custom-file-copier/releases/latest',
    downloadLabel: 'Releases',
    summary: 'Copies matching files out of large nested folders based on date ranges and extension filters while keeping the original directory layout.',
    highlights: [
      'Filter by Created or Modified date range (from date to date)',
      'Allow specific file extensions such as .pdf, .docx, .sql, .bak, or .xlsx',
      'Preserves the source folder hierarchy under the destination directory',
      'Progress tracking with optional checksum checks and a report of skipped or failed files'
    ],
    techStack: ['Python 3', 'Tkinter', 'pathlib', 'shutil', 'datetime', 'hashlib', 'PyInstaller'],
    commandLabel: 'Build command',
    buildCmd: 'pyinstaller --noconfirm --onefile --windowed --name "CustomFileCopier" main.py'
  },
  'inventory-system': {
    title: 'Small Inventory System',
    category: 'Web Application',
    artifact: 'Flask + SQLite',
    architecture: 'Server-rendered Flask app with SQLite',
    license: 'MIT License',
    github: 'https://github.com/digvijaypankar/Small-Inventory-System',
    download: 'https://digvijaypankar.github.io/Small-Inventory-System',
    downloadLabel: 'Live demo',
    summary: 'Lightweight web app for small businesses to track products, low-stock thresholds, suppliers, and purchase orders with CSV export.',
    highlights: [
      'SKU catalog with unit price, stock on hand, and reorder levels',
      'Flags items that drop below their reorder threshold',
      'Supplier directory linked to purchase orders and incoming stock entries',
      'Endpoints for stock additions, issues, and adjustments',
      'CSV export of transaction logs for monthly checks'
    ],
    techStack: ['Python', 'Flask', 'SQLite3', 'HTML5', 'CSS3', 'Bootstrap 5', 'JavaScript', 'Jinja2'],
    commandLabel: 'Run command',
    buildCmd: 'python -m flask run'
  },
  'face-attendance': {
    title: 'Face Detection Attendance System',
    category: 'Hardware & Computer Vision',
    artifact: 'Python source',
    architecture: 'OpenCV webcam script + MS SQL Server',
    license: 'Open Source',
    github: 'https://github.com/digvijaypankar/FaceDetection-Attendance',
    download: 'https://github.com/digvijaypankar/FaceDetection-Attendance/releases',
    downloadLabel: 'Releases',
    summary: 'Real-time webcam attendance logger using OpenCV Haar Cascades and LBPH face recognition, saving attendance rows to MS SQL Server.',
    highlights: [
      'Dataset capture script (capture_dataset.py) and LBPH trainer producing trainer.yml and labels.json',
      'Live webcam face detection via OpenCV Haar-Cascade classifiers',
      'Logs attendance to MS SQL Server (FaceAttendanceDB) through pyodbc',
      'Prevents duplicate entries for the same person on the same date'
    ],
    techStack: ['Python 3', 'OpenCV (cv2)', 'LBPH Recognizer', 'MS SQL Server', 'pyodbc', 'NumPy'],
    commandLabel: 'Run command',
    buildCmd: 'python Face.py'
  },
  'home-automation': {
    title: 'Home Automation Using Arduino and Bluetooth Control',
    category: 'Hardware & Embedded',
    artifact: 'Arduino sketch (.ino)',
    architecture: 'ATmega328P microcontroller + HC-05 serial',
    license: 'Open Source Hardware',
    github: 'https://github.com/digvijaypankar/Home-Automation-Bluetooth',
    download: 'https://github.com/digvijaypankar/Home-Automation-Bluetooth/blob/main/README.md',
    downloadLabel: 'Wiring & protocol',
    summary: 'Arduino Uno sketch controlling a 4-channel relay board over an HC-05 Bluetooth module at 9600 baud. Relays always start off after a reset or power cut.',
    highlights: [
      'Arduino Uno (ATmega328P) C/C++ sketch using SoftwareSerial on pins 10 and 11 at 9600 baud',
      'Supports configurable Active-LOW or Active-HIGH 4-channel relay boards',
      'Forces all relay outputs off on reset or power recovery',
      'Single-character serial commands: 1-4 ON, A-D OFF, 9/0 all ON/OFF, ? status'
    ],
    techStack: ['Arduino (C/C++)', 'ATmega328P', 'HC-05 Bluetooth', 'SoftwareSerial', '4-Channel Relay'],
    commandLabel: 'Compile command',
    buildCmd: 'arduino-cli compile --fqbn arduino:avr:uno .'
  }
};

let lastFocusedElement = null;

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initMobileNav();
  updateFilterCounts();
  initProjectFilters();
  initContactForm();
  initModalEvents();
  updateFooterYear();
});

function initTheme() {
  const toggleBtn = document.getElementById('themeToggle');
  const label = document.getElementById('themeLabel');
  const root = document.documentElement;

  const syncLabel = () => {
    const current = root.getAttribute('data-theme') || 'light';
    if (label) label.textContent = current === 'dark' ? 'Light' : 'Dark';
    if (toggleBtn) {
      toggleBtn.setAttribute(
        'aria-label',
        current === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'
      );
    }
  };

  syncLabel();

  if (toggleBtn) {
    toggleBtn.addEventListener('click', () => {
      const current = root.getAttribute('data-theme') || 'light';
      const next = current === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      localStorage.setItem('portfolio-theme', next);
      syncLabel();
    });
  }
}

function initMobileNav() {
  const menuBtn = document.getElementById('menuToggle');
  const menuLabel = document.getElementById('menuLabel');
  const nav = document.getElementById('siteNav');

  if (!menuBtn || !nav) return;

  const closeMenu = () => {
    nav.classList.remove('open');
    menuBtn.setAttribute('aria-expanded', 'false');
    if (menuLabel) menuLabel.textContent = 'Menu';
  };

  menuBtn.addEventListener('click', () => {
    const isOpen = nav.classList.toggle('open');
    menuBtn.setAttribute('aria-expanded', String(isOpen));
    if (menuLabel) menuLabel.textContent = isOpen ? 'Close' : 'Menu';
  });

  nav.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', closeMenu);
  });
}

function updateFilterCounts() {
  const rows = Array.from(document.querySelectorAll('.project-row'));
  const counts = {
    all: rows.length,
    desktop: rows.filter((r) => r.dataset.category === 'desktop').length,
    web: rows.filter((r) => r.dataset.category === 'web').length,
    hardware: rows.filter((r) => r.dataset.category === 'hardware').length
  };

  const setCount = (id, value) => {
    const el = document.getElementById(id);
    if (el) el.textContent = String(value);
  };

  setCount('countAll', counts.all);
  setCount('countDesktop', counts.desktop);
  setCount('countWeb', counts.web);
  setCount('countHardware', counts.hardware);
}

function initProjectFilters() {
  const tabs = document.querySelectorAll('.filter-tab');
  const searchInput = document.getElementById('projectSearch');

  const getActiveCategory = () => {
    const active = document.querySelector('.filter-tab.active');
    return active ? active.dataset.filter : 'all';
  };

  tabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      tabs.forEach((t) => {
        t.classList.remove('active');
        t.setAttribute('aria-selected', 'false');
      });
      tab.classList.add('active');
      tab.setAttribute('aria-selected', 'true');
      applyFilters(tab.dataset.filter, searchInput ? searchInput.value : '');
    });
  });

  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      applyFilters(getActiveCategory(), e.target.value);
    });
  }
}

function applyFilters(category, rawQuery) {
  const query = rawQuery.toLowerCase().trim();
  const rows = document.querySelectorAll('.project-row');
  const emptyState = document.getElementById('emptyState');
  let visibleCount = 0;

  rows.forEach((row) => {
    const matchesCategory = category === 'all' || row.dataset.category === category;
    const searchable = `${row.dataset.keywords || ''} ${row.textContent}`.toLowerCase();
    const matchesQuery = !query || searchable.includes(query);

    if (matchesCategory && matchesQuery) {
      row.hidden = false;
      visibleCount += 1;
    } else {
      row.hidden = true;
    }
  });

  if (emptyState) {
    emptyState.hidden = visibleCount > 0;
  }
}

function initModalEvents() {
  const modal = document.getElementById('projectModal');
  if (!modal) return;

  modal.addEventListener('click', (e) => {
    if (e.target === modal) window.closeProjectModal();
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modal.classList.contains('active')) {
      window.closeProjectModal();
    }
  });
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

window.openProjectModal = function (projectId) {
  const modal = document.getElementById('projectModal');
  const categoryEl = document.getElementById('modalCategory');
  const body = document.getElementById('modalBody');
  const spec = projectSpecs[projectId];

  if (!modal || !body || !spec) return;

  lastFocusedElement = document.activeElement;
  if (categoryEl) categoryEl.textContent = spec.category;

  const highlights = spec.highlights.map((item) => `<li>${escapeHtml(item)}</li>`).join('');
  const stackLine = spec.techStack.map((item) => escapeHtml(item)).join(' · ');

  body.innerHTML = `
    <h2 id="modalTitle">${escapeHtml(spec.title)}</h2>
    <p class="modal-summary">${escapeHtml(spec.summary)}</p>

    <dl class="modal-facts">
      <div>
        <dt>Output</dt>
        <dd><code>${escapeHtml(spec.artifact)}</code></dd>
      </div>
      <div>
        <dt>Setup</dt>
        <dd>${escapeHtml(spec.architecture)}</dd>
      </div>
      <div>
        <dt>License</dt>
        <dd>${escapeHtml(spec.license)}</dd>
      </div>
    </dl>

    <div class="modal-section">
      <h3>What it does</h3>
      <ul>${highlights}</ul>
    </div>

    <div class="modal-section">
      <h3>${escapeHtml(spec.commandLabel)}</h3>
      <div class="modal-cmd-wrap"><pre class="modal-cmd"><code>${escapeHtml(spec.buildCmd)}</code></pre></div>
    </div>

    <div class="modal-section">
      <h3>Stack</h3>
      <p class="modal-stack-text">${stackLine}</p>
    </div>

    <div class="modal-links">
      <a href="${escapeHtml(spec.github)}" target="_blank" rel="noopener noreferrer">GitHub &#8599;</a>
      <a href="${escapeHtml(spec.download)}" target="_blank" rel="noopener noreferrer">${escapeHtml(spec.downloadLabel)} &#8599;</a>
    </div>
  `;

  modal.classList.add('active');
  modal.setAttribute('aria-hidden', 'false');
  document.body.style.overflow = 'hidden';

  const closeBtn = modal.querySelector('.modal-close');
  if (closeBtn) closeBtn.focus();
};

window.closeProjectModal = function () {
  const modal = document.getElementById('projectModal');
  if (!modal) return;

  modal.classList.remove('active');
  modal.setAttribute('aria-hidden', 'true');
  document.body.style.overflow = '';

  if (lastFocusedElement && typeof lastFocusedElement.focus === 'function') {
    lastFocusedElement.focus();
    lastFocusedElement = null;
  }
};

window.copyToClipboard = function (text, btn) {
  const onSuccess = () => {
    showToast(`Copied ${text}`);
    if (btn) {
      const original = btn.textContent;
      btn.textContent = 'Copied';
      setTimeout(() => {
        btn.textContent = original;
      }, 1800);
    }
  };

  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(onSuccess).catch(() => {
      showToast('Could not copy automatically.');
    });
  } else {
    showToast('Could not copy automatically.');
  }
};

let toastTimer = null;
function showToast(message) {
  const toast = document.getElementById('toast');
  if (!toast) return;

  toast.textContent = message;
  toast.classList.add('show');

  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.classList.remove('show');
  }, 2400);
}

function initContactForm() {
  const form = document.getElementById('contactForm');
  const feedback = document.getElementById('formFeedback');
  if (!form) return;

  form.addEventListener('submit', (event) => {
    event.preventDefault();

    const name = document.getElementById('name').value.trim();
    const email = document.getElementById('email').value.trim();
    const subject = document.getElementById('subject').value.trim();
    const message = document.getElementById('message').value.trim();

    const body = `From: ${name} (${email})\n\n${message}`;
    const mailtoUrl = `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;

    if (feedback) {
      feedback.textContent = `Opening email draft to ${CONTACT_EMAIL}...`;
    }

    window.location.href = mailtoUrl;
  });
}

function updateFooterYear() {
  const yearEl = document.getElementById('currentYear');
  if (yearEl) {
    yearEl.textContent = String(new Date().getFullYear());
  }
}

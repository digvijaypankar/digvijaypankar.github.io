/**
 * Compatibility wrapper - loads app.js
 */
importScripts ? null : (function() {
  const s = document.createElement('script');
  s.src = 'app.js';
  document.head.appendChild(s);
})();

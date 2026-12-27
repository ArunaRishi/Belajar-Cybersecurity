// Inventra Lab - Widget Pencarian Frontend
// [FIXED - MODUL 2] Menggunakan textContent agar aman dari DOM XSS (CWE-79).

export function renderSearchBanner(element, userKeyword) {
  element.textContent = 'Menampilkan hasil pencarian untuk: ' + userKeyword;
}

export function renderSafeCount(element, total) {
  element.textContent = 'Total item ditemukan: ' + String(total);
}

// pms/statics/js/live_search.js
document.addEventListener('DOMContentLoaded', function () {
  const input = document.getElementById('live-search-input');
  if (!input) return; // el componente no está en esta página, salir

  const targetId = input.dataset.target;
  const container = document.getElementById(targetId);
  if (!container) return;

  input.addEventListener('input', function () {
    const query = input.value.toLowerCase().trim();
    Array.from(container.children).forEach(function (card) {
      const text = (card.dataset.search || '').toLowerCase();
      card.style.display = text.includes(query) ? '' : 'none';
    });
  });
});

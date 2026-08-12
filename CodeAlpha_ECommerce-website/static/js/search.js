const searchForms = document.querySelectorAll('form[role="search"]');
searchForms.forEach((form) => {
  form.addEventListener('submit', () => {
    const input = form.querySelector('input[type="search"]');
    if (input && !input.value.trim()) {
      input.focus();
    }
  });
});

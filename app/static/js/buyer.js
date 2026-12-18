document.addEventListener('DOMContentLoaded', () => {
  if (!requireUser()) return;

  const addButton = document.getElementById('add-to-cart');
  if (addButton) {
    const feedback = document.getElementById('product-feedback');
    addButton.addEventListener('click', () => {
      const id = parseInt(addButton.dataset.id, 10);
      if (!Number.isInteger(id)) return;
      const cart = getCart();
      const item = cart.find((entry) => entry.id === id);
      if (item) {
        item.quantity += 1;
      } else {
        cart.push({ id: id, quantity: 1 });
      }
      saveCart(cart);
      showFeedback(feedback, 'Added to cart.', 'success');
    });
  }

  const changeButton = document.getElementById('change-username');
  if (changeButton) {
    const nameEl = document.getElementById('account-username');
    const feedback = document.getElementById('account-feedback');
    if (nameEl) nameEl.textContent = getUser();
    changeButton.addEventListener('click', () => {
      showFeedback(feedback, 'Changing username...', 'info');
      clearUser();
      window.location.href = '/gate';
    });
  }
});

document.addEventListener('DOMContentLoaded', async () => {
  if (!requireUser()) return;

  const loading = document.getElementById('cart-loading');
  const empty = document.getElementById('cart-empty');
  const content = document.getElementById('cart-content');
  const list = document.getElementById('cart-items');
  const totalEl = document.getElementById('cart-total');
  const buyButton = document.getElementById('buy-button');
  const feedback = document.getElementById('cart-feedback');
  let products = [];

  function makeButton(label, iconName) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'btn btn-secondary btn-small';
    const icon = document.createElement('img');
    icon.className = 'icon';
    icon.src = '/static/icons/' + iconName + '.svg';
    icon.alt = '';
    icon.width = 18;
    icon.height = 18;
    button.append(icon, document.createTextNode(label));
    return button;
  }

  function render() {
    const cart = getCart();
    list.innerHTML = '';
    let total = 0;
    cart.forEach((item) => {
      const product = products.find((entry) => entry.id === item.id);
      if (!product) return;
      total += product.price * item.quantity;

      const li = document.createElement('li');
      li.className = 'cart-item';

      const link = document.createElement('a');
      link.className = 'cart-item-link';
      link.href = '/product/' + product.id;
      const image = document.createElement('img');
      image.src = product.image_url;
      image.alt = product.name;
      image.loading = 'lazy';
      const info = document.createElement('div');
      info.className = 'cart-item-info';
      const name = document.createElement('span');
      name.className = 'cart-item-name';
      name.textContent = product.name;
      const price = document.createElement('span');
      price.className = 'cart-item-price';
      price.textContent = money(product.price) + ' each';
      info.append(name, price);
      link.append(image, info);

      const actions = document.createElement('div');
      actions.className = 'cart-item-actions';
      const qty = document.createElement('span');
      qty.className = 'cart-qty';
      qty.textContent = 'Qty ' + item.quantity;

      const addButton = makeButton('Add', 'add');
      addButton.setAttribute('aria-label', 'Add one ' + product.name);
      addButton.addEventListener('click', () => {
        const current = getCart();
        const found = current.find((entry) => entry.id === product.id);
        if (!found) return;
        found.quantity += 1;
        saveCart(current);
        render();
      });

      const removeButton = makeButton('Remove', 'delete');
      removeButton.setAttribute('aria-label', 'Remove ' + product.name);
      removeButton.addEventListener('click', () => {
        const next = getCart().filter((entry) => entry.id !== product.id);
        saveCart(next);
        setView();
      });

      actions.append(qty, addButton, removeButton);
      li.append(link, actions);
      list.appendChild(li);
    });
    totalEl.textContent = money(total);
  }

  function setView() {
    loading.hidden = true;
    const valid = getCart().filter((item) => products.some((product) => product.id === item.id));
    saveCart(valid);
    if (!valid.length) {
      empty.hidden = false;
      content.hidden = true;
      return;
    }
    empty.hidden = true;
    content.hidden = false;
    render();
  }

  try {
    const response = await fetch('/api/products');
    if (!response.ok) throw new Error('bad response');
    const data = await response.json();
    products = data.products || [];
  } catch (error) {
    loading.className = 'feedback error';
    loading.textContent = 'Could not load your cart. Please refresh the page.';
    return;
  }
  setView();

  buyButton.addEventListener('click', async () => {
    const cart = getCart();
    if (!cart.length) return;
    hideFeedback(feedback);
    buyButton.disabled = true;
    buyButton.textContent = 'Placing order...';
    try {
      const response = await fetch('/api/checkout', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: getUser(),
          items: cart.map((item) => ({ product_id: item.id, quantity: item.quantity })),
        }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok || !data.ok) {
        throw new Error(data.error || 'Could not place order. Please try again.');
      }
      localStorage.removeItem(CART_KEY);
      updateCartBadge();
      window.location.href = '/orders?placed=1';
    } catch (error) {
      showFeedback(feedback, error.message || 'Could not place order. Please try again.', 'error');
      buyButton.disabled = false;
      buyButton.textContent = 'Buy';
    }
  });
});

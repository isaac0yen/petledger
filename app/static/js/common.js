const USER_KEY = 'petledger_username';
const CART_KEY = 'petledger_cart';

function getUser() {
  return (localStorage.getItem(USER_KEY) || '').trim();
}

function setCookieUser(name) {
  document.cookie = 'petledger_user=' + encodeURIComponent(name) + '; path=/; max-age=31536000; SameSite=Lax';
}

function clearCookieUser() {
  document.cookie = 'petledger_user=; path=/; max-age=0; SameSite=Lax';
}

function setUser(name) {
  localStorage.setItem(USER_KEY, name);
  setCookieUser(name);
}

function clearUser() {
  localStorage.removeItem(USER_KEY);
  clearCookieUser();
}

function syncCookie() {
  const name = getUser();
  if (name) setCookieUser(name);
}

function getCart() {
  try {
    const raw = JSON.parse(localStorage.getItem(CART_KEY) || '[]');
    if (!Array.isArray(raw)) return [];
    return raw.filter((item) => item && Number.isInteger(item.id) && Number.isInteger(item.quantity) && item.quantity > 0);
  } catch (error) {
    return [];
  }
}

function saveCart(cart) {
  localStorage.setItem(CART_KEY, JSON.stringify(cart));
  updateCartBadge();
}

function cartCount(cart) {
  return cart.reduce((sum, item) => sum + item.quantity, 0);
}

function updateCartBadge() {
  const badge = document.getElementById('cart-badge');
  if (!badge) return;
  const count = cartCount(getCart());
  badge.textContent = String(count);
  badge.hidden = count === 0;
}

function requireUser() {
  syncCookie();
  if (!getUser()) {
    window.location.replace('/gate');
    return false;
  }
  return true;
}

function showFeedback(element, message, kind) {
  if (!element) return;
  element.textContent = message;
  element.className = 'feedback ' + (kind || 'info');
  element.hidden = !message;
}

function hideFeedback(element) {
  if (!element) return;
  element.hidden = true;
  element.textContent = '';
}

function money(value) {
  return '₦' + Number(value).toLocaleString('en-NG', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

document.addEventListener('DOMContentLoaded', updateCartBadge);

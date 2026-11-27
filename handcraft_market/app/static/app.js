// Клиенттік көмекші: JWT-токенді сақтау және API-ге сұраныс жіберу
const Api = {
  token: () => localStorage.getItem("token"),
  async call(url, opts = {}) {
    opts.headers = Object.assign({"Content-Type": "application/json"}, opts.headers || {});
    if (Api.token()) opts.headers["Authorization"] = "Bearer " + Api.token();
    const r = await fetch(url, opts);
    if (r.status === 401) { localStorage.removeItem("token"); }
    const data = r.status === 204 ? null : await r.json().catch(() => null);
    if (!r.ok) throw Api.errorText(data, r.status);
    return data;
  },
  errorText(data, code) {
    if (data && data.errors) return data.errors.map(e => `${e.field}: ${e.message}`).join("; ");
    if (data && data.detail) return typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
    return "Қате: " + code;
  },
  money: v => Number(v).toLocaleString("ru-RU") + " ₸",
};
function show(el, text, ok) { el.textContent = text; el.className = "msg " + (ok ? "ok" : "err"); }
async function refreshNav() {
  const nav = document.getElementById("auth-nav");
  if (!nav) return;
  if (!Api.token()) { nav.innerHTML = '<a href="/login">Кіру</a> <a href="/register">Тіркелу</a>'; return; }
  try {
    const me = await Api.call("/api/auth/me");
    const cart = await Api.call("/api/cart");
    nav.innerHTML = `<a href="/cart">Себет<span class="badge">${cart.count}</span></a>` +
      `<a href="/account">${me.full_name}</a>` + (me.role === "admin" ? '<a href="/admin">Әкімші</a>' : "") +
      '<a href="#" onclick="localStorage.removeItem(\'token\');location.href=\'/\'">Шығу</a>';
  } catch (e) { nav.innerHTML = '<a href="/login">Кіру</a> <a href="/register">Тіркелу</a>'; }
}
async function addToCart(id, qty = 1) {
  if (!Api.token()) { location.href = "/login"; return; }
  try { await Api.call("/api/cart/items", {method: "POST", body: JSON.stringify({product_id: id, quantity: qty})});
        refreshNav(); alert("Себетке қосылды"); } catch (e) { alert(e); }
}
document.addEventListener("DOMContentLoaded", refreshNav);

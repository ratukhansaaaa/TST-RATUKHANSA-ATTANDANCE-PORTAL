const TOKEN_KEY = "tst_token";

// ===== Token Management =====
const getToken = () => localStorage.getItem(TOKEN_KEY);
const setToken = (t) => {
  if (t) {
    localStorage.setItem(TOKEN_KEY, t);
  }
  refreshToken();
};
const clearToken = () => {
  localStorage.removeItem(TOKEN_KEY);
  refreshToken();
};

function refreshToken() {
  const t = getToken();
  const statusBadge = document.getElementById("statusBadge");
  const tokenPreview = document.getElementById("tokenPreview");
  const logoutBtn = document.getElementById("btnLogout");
  const authPanel = document.getElementById("authPanel");
  const portalContainer = document.getElementById("portalPanels");
  const userMenu = document.getElementById("userMenu");
  const sessionLink = document.getElementById("sessionLink");

  if (!t) {
    // Show auth panel only
    if (authPanel) authPanel.style.display = "flex";
    if (portalContainer) portalContainer.style.display = "none";
    if (statusBadge) {
      statusBadge.textContent = "Offline";
      statusBadge.className = "badge badge-offline";
    }
    if (userMenu) userMenu.style.display = "none";
  } else {
    // Show portal only
    if (authPanel) authPanel.style.display = "none";
    if (portalContainer) portalContainer.style.display = "flex";
    if (statusBadge) {
      statusBadge.textContent = "Online";
      statusBadge.className = "badge badge-online";
    }
    if (userMenu) userMenu.style.display = "flex";
    
    // Update token preview
    if (tokenPreview) {
      tokenPreview.textContent = t.length > 40 ? t.slice(0, 20) + "..." + t.slice(-10) : t;
    }
  }
}

// ===== Sidebar Navigation =====
function setupSidebarNav() {
  const menuItems = document.querySelectorAll(".menu-item");
  const panels = document.querySelectorAll(".portal-panel");

  menuItems.forEach((item) => {
    item.addEventListener("click", (e) => {
      e.preventDefault();
      const target = item.getAttribute("href");

      // Update active menu
      menuItems.forEach((m) => m.parentElement.classList.remove("active"));
      item.parentElement.classList.add("active");

      // Show target panel
      panels.forEach((p) => (p.style.display = "none"));
      const targetPanel = document.querySelector(target);
      if (targetPanel) targetPanel.style.display = "block";
    });
  });
}

// ===== API Calls =====
async function api(method, path, body = null) {
  const headers = { "content-type": "application/json" };
  const token = getToken();
  if (token) headers["authorization"] = `Bearer ${token}`;

  const res = await fetch(path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : null,
  });

  const text = await res.text();
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    data = text;
  }

  return { ok: res.ok, status: res.status, data };
}

// ===== UI Helpers =====
const show = (id, obj) => {
  const el = document.getElementById(id);
  const text = typeof obj === "string" ? obj : JSON.stringify(obj, null, 2);
  el.textContent = text;
};

const showLoading = (btnId) => {
  const btn = document.getElementById(btnId);
  const text = btn.querySelector(".btn-text");
  const loader = btn.querySelector(".btn-loader");
  if (text) text.style.display = "none";
  if (loader) loader.style.display = "inline";
  btn.disabled = true;
};

const hideLoading = (btnId) => {
  const btn = document.getElementById(btnId);
  const text = btn.querySelector(".btn-text");
  const loader = btn.querySelector(".btn-loader");
  if (text) text.style.display = "inline";
  if (loader) loader.style.display = "none";
  btn.disabled = false;
};

const setOutputClass = (id, type) => {
  const el = document.getElementById(id);
  el.className = `output ${type}`;
};

// ===== Register =====
const btnRegister = document.getElementById("btnRegister");
if (btnRegister) {
  btnRegister.addEventListener("click", async () => {
    const username = document.getElementById("regUser").value.trim();
    const password = document.getElementById("regPass").value;
    const role = document.getElementById("regRole").value;

    if (!username || !password) {
      show("regOut", "⚠️ Username dan password tidak boleh kosong");
      setOutputClass("regOut", "error");
      return;
    }

    showLoading("btnRegister");
    const r = await api("POST", "/api/auth/register", { username, password, role });
    hideLoading("btnRegister");

    show("regOut", r);
    setOutputClass("regOut", r.ok ? "success" : "error");

    if (r.ok) {
      document.getElementById("regUser").value = "";
      document.getElementById("regPass").value = "";
    }
  });
}

// ===== Login =====
const btnLogin = document.getElementById("btnLogin");
if (btnLogin) {
  btnLogin.addEventListener("click", async () => {
    const username = document.getElementById("logUser").value.trim();
    const password = document.getElementById("logPass").value;

    if (!username || !password) {
      show("logOut", "⚠️ Username dan password tidak boleh kosong");
      setOutputClass("logOut", "error");
      return;
    }

    showLoading("btnLogin");
    const r = await api("POST", "/api/auth/login", { username, password });
    hideLoading("btnLogin");

    show("logOut", r);
    setOutputClass("logOut", r.ok ? "success" : "error");

    if (r.ok) {
      const token = r.data.access_token || r.data.token || r.data.jwt;
      if (token) {
        setToken(token);
        document.getElementById("logUser").value = "";
        document.getElementById("logPass").value = "";
        // Update username display if available
        const usernameEl = document.getElementById("username");
        if (usernameEl && r.data.user) {
          usernameEl.textContent = r.data.user.username || "User";
        }
      }
    }
  });
}

// ===== Me =====
const btnMe = document.getElementById("btnMe");
if (btnMe) {
  btnMe.addEventListener("click", async () => {
    showLoading("btnMe");
    const r = await api("GET", "/api/auth/me");
    hideLoading("btnMe");
    show("meOut", r);
    setOutputClass("meOut", r.ok ? "success" : "error");
    
    // Update username if available
    if (r.ok && r.data.sub) {
      const usernameEl = document.getElementById("username");
      if (usernameEl) {
        usernameEl.textContent = r.data.sub;
      }
    }
  });
}

// ===== Logout =====
const btnLogout = document.getElementById("btnLogout");
if (btnLogout) {
  btnLogout.addEventListener("click", async () => {
    clearToken();
    const meOut = document.getElementById("meOut");
    if (meOut) {
      show("meOut", "✓ Logged out successfully");
      setOutputClass("meOut", "success");
    }
  });
}

// ===== Check-in =====
const btnCheckin = document.getElementById("btnCheckin");
if (btnCheckin) {
  btnCheckin.addEventListener("click", async () => {
    const event_id = document.getElementById("ciEvent").value.trim();
    const ticket_id = document.getElementById("ciTicket").value.trim();

    if (!event_id || !ticket_id) {
      show("ciOut", "⚠️ Event ID dan Ticket ID tidak boleh kosong");
      setOutputClass("ciOut", "error");
      return;
    }

    if (!getToken()) {
      show("ciOut", "⚠️ Anda harus login terlebih dahulu");
      setOutputClass("ciOut", "error");
      return;
    }

    showLoading("btnCheckin");
    const r = await api("POST", "/api/checkins", { event_id, ticket_id });
    hideLoading("btnCheckin");

    show("ciOut", r);
    setOutputClass("ciOut", r.ok ? "success" : "error");

    if (r.ok) {
      document.getElementById("ciTicket").value = "";
    }
  });
}

// ===== Attendance =====
const btnAttendance = document.getElementById("btnAttendance");
if (btnAttendance) {
  btnAttendance.addEventListener("click", async () => {
    const eid = document.getElementById("attEvent").value.trim();

    if (!eid) {
      show("attOut", "⚠️ Event ID tidak boleh kosong");
      setOutputClass("attOut", "error");
      return;
    }

    if (!getToken()) {
      show("attOut", "⚠️ Anda harus login terlebih dahulu");
      setOutputClass("attOut", "error");
      return;
    }

    showLoading("btnAttendance");
    const r = await api("GET", `/api/attendance/${encodeURIComponent(eid)}`);
    hideLoading("btnAttendance");

    show("attOut", r);
    setOutputClass("attOut", r.ok ? "success" : "error");
  });
}

// ===== Initialize =====
document.addEventListener("DOMContentLoaded", () => {
  refreshToken();
  setupSidebarNav();
});
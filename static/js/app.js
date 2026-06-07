/* ── State ───────────────────────────────────────────────────────────────────── */
const API = "/api/v1";
let allFieldsFlat = [];
let pendingDeleteId = null;

/* ── API helpers ─────────────────────────────────────────────────────────────── */
async function apiFetch(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(body.detail || `HTTP ${res.status}`);
  return body.data !== undefined ? body.data : body;
}

/* ── Tree ────────────────────────────────────────────────────────────────────── */
async function loadTree() {
  const container = document.getElementById("tree-container");
  container.innerHTML = `<div class="tree-loading"><div class="spinner"></div><span>Loading fields…</span></div>`;

  try {
    const [tree, flat] = await Promise.all([
      apiFetch(`${API}/fields/tree`),
      apiFetch(`${API}/fields/`),
    ]);
    allFieldsFlat = flat;
    renderTree(tree, container);
  } catch (err) {
    container.innerHTML = `<div class="tree-empty"><span class="tree-empty-icon">⚠</span><span>Failed to load: ${err.message}</span></div>`;
  }
}

function renderTree(tree, container) {
  if (!tree.length) {
    container.innerHTML = `
      <div class="tree-empty">
        <span class="tree-empty-icon">🌱</span>
        <span>No fields yet. Create your first root field to get started.</span>
      </div>`;
    return;
  }
  const root = document.createElement("div");
  root.className = "tree-root";
  tree.forEach(f => root.appendChild(buildNode(f, 0)));
  container.innerHTML = "";
  container.appendChild(root);
}

function buildNode(field, depth) {
  const depthIdx = Math.min(depth, 5);
  const hasChildren = field.children && field.children.length > 0;

  const node = document.createElement("div");
  node.className = "field-node";
  node.dataset.id = field.id;

  const row = document.createElement("div");
  row.className = "field-row";

  if (hasChildren) {
    const toggle = document.createElement("button");
    toggle.className = "toggle-btn";
    toggle.innerHTML = "▼";
    toggle.title = "Collapse";
    toggle.onclick = () => {
      const children = node.querySelector(".field-children");
      const collapsed = children.classList.toggle("collapsed");
      toggle.innerHTML = collapsed ? "▶" : "▼";
      toggle.title = collapsed ? "Expand" : "Collapse";
    };
    row.appendChild(toggle);
  } else {
    const spacer = document.createElement("span");
    spacer.className = "toggle-spacer";
    row.appendChild(spacer);
  }

  const dot = document.createElement("span");
  dot.className = "field-dot";
  dot.style.background = `var(--depth-${depthIdx})`;
  row.appendChild(dot);

  const info = document.createElement("div");
  info.className = "field-info";
  info.innerHTML = `
    <span class="field-name">${escHtml(field.name)}</span>
    <span class="field-label">${escHtml(field.label)}</span>
    <span class="badge badge-type">${escHtml(field.type)}</span>
    ${field.value ? `<span class="badge" style="background:#f0fdf4;color:#166534">= ${escHtml(field.value)}</span>` : ""}
  `;
  row.appendChild(info);

  const actions = document.createElement("div");
  actions.className = "field-actions";
  actions.innerHTML = `
    <button class="btn-ghost btn-ghost-add"    onclick="openCreateModal(${field.id})"  title="Add child">+ Child</button>
    <button class="btn-ghost btn-ghost-edit"   onclick="openEditModal(${field.id})"    title="Edit">✎ Edit</button>
    <button class="btn-ghost btn-ghost-delete" onclick="openDeleteModal(${field.id}, '${escAttr(field.name)}')" title="Delete">✕</button>
  `;
  row.appendChild(actions);
  node.appendChild(row);

  if (hasChildren) {
    const childWrap = document.createElement("div");
    childWrap.className = "field-children";
    field.children.forEach(c => childWrap.appendChild(buildNode(c, depth + 1)));
    node.appendChild(childWrap);
  }

  return node;
}

/* ── Modals ──────────────────────────────────────────────────────────────────── */
function openCreateModal(parentId = null) {
  setModalTitle("Create Field");
  resetForm();
  document.getElementById("form-submit-btn").textContent = "Create";
  populateParentDropdown(parentId);
  showModal();
}

async function openEditModal(fieldId) {
  setModalTitle("Edit Field");
  resetForm();
  document.getElementById("form-submit-btn").textContent = "Save Changes";
  try {
    const field = await apiFetch(`${API}/fields/${fieldId}`);
    document.getElementById("form-field-id").value = field.id;
    document.getElementById("form-name").value    = field.name;
    document.getElementById("form-label").value   = field.label;
    document.getElementById("form-type").value    = field.type;
    document.getElementById("form-value").value   = field.value || "";
    populateParentDropdown(field.parent_id, field.id);
    showModal();
  } catch (err) {
    showToast(`Failed to load field: ${err.message}`, "error");
  }
}

function openDeleteModal(fieldId, fieldName) {
  pendingDeleteId = fieldId;
  document.getElementById("delete-message").innerHTML =
    `Are you sure you want to delete <strong>${escHtml(fieldName)}</strong>?<br>
    <span style="color:var(--danger);font-size:.85rem">⚠ All child fields will also be permanently deleted.</span>`;
  document.getElementById("confirm-delete-btn").onclick = confirmDelete;
  document.getElementById("delete-overlay").classList.remove("hidden");
}
function closeDeleteModal() {
  pendingDeleteId = null;
  document.getElementById("delete-overlay").classList.add("hidden");
}
async function confirmDelete() {
  if (!pendingDeleteId) return;
  try {
    await apiFetch(`${API}/fields/${pendingDeleteId}`, { method: "DELETE" });
    closeDeleteModal();
    showToast("Field deleted successfully", "success");
    loadTree();
  } catch (err) {
    showToast(`Delete failed: ${err.message}`, "error");
  }
}

/* ── Form ────────────────────────────────────────────────────────────────────── */
async function submitForm(event) {
  event.preventDefault();
  hideFormError();

  const fieldId  = document.getElementById("form-field-id").value;
  const name     = document.getElementById("form-name").value.trim();
  const label    = document.getElementById("form-label").value.trim();
  const type     = document.getElementById("form-type").value;
  const value    = document.getElementById("form-value").value.trim() || null;
  const parentEl = document.getElementById("form-parent");
  const parentId = parentEl.value ? parseInt(parentEl.value, 10) : null;

  const btn = document.getElementById("form-submit-btn");
  btn.disabled = true;
  btn.textContent = "Saving…";

  try {
    if (fieldId) {
      const payload = {};
      if (name)  payload.name  = name;
      if (label) payload.label = label;
      payload.type = type;
      payload.value = value;
      payload.parent_id = parentId;
      await apiFetch(`${API}/fields/${fieldId}`, { method: "PUT", body: JSON.stringify(payload) });
      showToast("Field updated", "success");
    } else {
      await apiFetch(`${API}/fields/`, {
        method: "POST",
        body: JSON.stringify({ name, label, type, value, parent_id: parentId }),
      });
      showToast("Field created", "success");
    }
    closeModal();
    loadTree();
  } catch (err) {
    showFormError(err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = fieldId ? "Save Changes" : "Create";
  }
}

function populateParentDropdown(selectedId = null, excludeId = null) {
  const select = document.getElementById("form-parent");
  select.innerHTML = `<option value="">— None (root field) —</option>`;
  allFieldsFlat.filter(f => f.id !== excludeId).forEach(f => {
    const opt = document.createElement("option");
    opt.value = f.id;
    opt.textContent = `${f.label} (${f.name})`;
    if (f.id === selectedId) opt.selected = true;
    select.appendChild(opt);
  });
}

/* ── Modal helpers ───────────────────────────────────────────────────────────── */
function showModal()  { document.getElementById("modal-overlay").classList.remove("hidden"); }
function closeModal() { document.getElementById("modal-overlay").classList.add("hidden"); resetForm(); }
function setModalTitle(t) { document.getElementById("modal-title").textContent = t; }
function resetForm() {
  document.getElementById("field-form").reset();
  document.getElementById("form-field-id").value = "";
  hideFormError();
}
function showFormError(msg)  { const el = document.getElementById("form-error"); el.textContent = msg; el.classList.remove("hidden"); }
function hideFormError()     { document.getElementById("form-error").classList.add("hidden"); }

document.getElementById("modal-overlay").addEventListener("click", e => { if (e.target === e.currentTarget) closeModal(); });
document.getElementById("delete-overlay").addEventListener("click", e => { if (e.target === e.currentTarget) closeDeleteModal(); });

/* ── Toast ───────────────────────────────────────────────────────────────────── */
let toastTimer;
function showToast(msg, type = "info") {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.className = `toast ${type}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("hidden"), 3500);
}

/* ── Utils ───────────────────────────────────────────────────────────────────── */
function escHtml(str) {
  return String(str ?? "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}
function escAttr(str) { return String(str ?? "").replace(/'/g, "\\'"); }

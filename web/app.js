/**
 * TaskFlow Frontend Application Logic
 */

// State
let tasks = [];
let activeFilter = 'all';
let searchQuery = '';

// DOM Elements
const tasksList = document.getElementById('tasks-list');
const emptyState = document.getElementById('empty-state');
const emptyTitle = document.getElementById('empty-title');
const emptyDesc = document.getElementById('empty-desc');
const addTaskForm = document.getElementById('add-task-form');
const taskInput = document.getElementById('task-input');
const searchInput = document.getElementById('search-input');
const clearSearchBtn = document.getElementById('clear-search');
const filterTabs = document.querySelectorAll('.filter-tab');
const clearCompletedBtn = document.getElementById('clear-completed-btn');
const themeToggle = document.getElementById('theme-toggle');

// Stat Elements
const statTotal = document.getElementById('stat-total');
const statPending = document.getElementById('stat-pending');
const statCompleted = document.getElementById('stat-completed');
const progressBar = document.getElementById('progress-bar');
const progressPercent = document.getElementById('progress-percent');
const badgeAll = document.getElementById('badge-all');
const badgePending = document.getElementById('badge-pending');
const badgeCompleted = document.getElementById('badge-completed');

// ==========================================
// Initialization
// ==========================================

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  fetchTasks();
  setupEventListeners();
  if (window.lucide) {
    lucide.createIcons();
  }
});

function initTheme() {
  const savedTheme = localStorage.getItem('taskflow_theme') || 'dark';
  if (savedTheme === 'light') {
    document.body.classList.remove('dark-theme');
    document.body.classList.add('light-theme');
  } else {
    document.body.classList.remove('light-theme');
    document.body.classList.add('dark-theme');
  }
}

// ==========================================
// Event Listeners
// ==========================================

function setupEventListeners() {
  // Add task form
  addTaskForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const description = taskInput.value.trim();
    if (!description) return;

    await addTask(description);
    taskInput.value = '';
    taskInput.focus();
  });

  // Filter tabs
  filterTabs.forEach(tab => {
    tab.addEventListener('click', () => {
      filterTabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      activeFilter = tab.dataset.filter;
      renderTasks();
    });
  });

  // Search input
  searchInput.addEventListener('input', (e) => {
    searchQuery = e.target.value.toLowerCase().trim();
    clearSearchBtn.classList.toggle('hidden', searchQuery.length === 0);
    renderTasks();
  });

  // Clear search
  clearSearchBtn.addEventListener('click', () => {
    searchInput.value = '';
    searchQuery = '';
    clearSearchBtn.classList.add('hidden');
    searchInput.focus();
    renderTasks();
  });

  // Clear completed tasks
  clearCompletedBtn.addEventListener('click', async () => {
    if (confirm('Clear all completed tasks?')) {
      await clearCompleted();
    }
  });

  // Theme toggle
  themeToggle.addEventListener('click', () => {
    const isDark = document.body.classList.contains('dark-theme');
    if (isDark) {
      document.body.classList.remove('dark-theme');
      document.body.classList.add('light-theme');
      localStorage.setItem('taskflow_theme', 'light');
    } else {
      document.body.classList.remove('light-theme');
      document.body.classList.add('dark-theme');
      localStorage.setItem('taskflow_theme', 'dark');
    }
    if (window.lucide) lucide.createIcons();
  });

  // Keyboard shortcut: '/' to focus search
  window.addEventListener('keydown', (e) => {
    if (e.key === '/' && document.activeElement !== taskInput && document.activeElement !== searchInput) {
      e.preventDefault();
      searchInput.focus();
    }
  });
}

// ==========================================
// API Operations
// ==========================================

async function fetchTasks() {
  try {
    const res = await fetch('/api/tasks');
    if (!res.ok) throw new Error('Failed to load tasks');
    tasks = await res.json();
    renderTasks();
    updateStats();
  } catch (err) {
    console.error(err);
    showToast('Failed to connect to backend server', 'error');
  }
}

async function addTask(description) {
  try {
    const res = await fetch('/api/tasks', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ description })
    });
    if (!res.ok) throw new Error('Failed to add task');
    const newTask = await res.json();
    tasks.push(newTask);
    renderTasks();
    updateStats();
    showToast('Task added successfully', 'success');
  } catch (err) {
    console.error(err);
    showToast('Failed to add task', 'error');
  }
}

async function toggleTask(id) {
  const task = tasks.find(t => t.id === id);
  if (!task) return;

  const newStatus = !task.completed;
  try {
    const res = await fetch(`/api/tasks/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ completed: newStatus })
    });
    if (!res.ok) throw new Error('Failed to update task');
    task.completed = newStatus;
    renderTasks();
    updateStats();

    if (newStatus) {
      checkAllCompletedCelebration();
    }
  } catch (err) {
    console.error(err);
    showToast('Failed to update task', 'error');
  }
}

async function updateTaskDescription(id, newDesc) {
  try {
    const res = await fetch(`/api/tasks/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ description: newDesc })
    });
    if (!res.ok) throw new Error('Failed to update task');
    const task = tasks.find(t => t.id === id);
    if (task) task.description = newDesc;
    renderTasks();
    showToast('Task updated', 'success');
  } catch (err) {
    console.error(err);
    showToast('Failed to update task', 'error');
  }
}

async function deleteTask(id) {
  try {
    const res = await fetch(`/api/tasks/${id}`, {
      method: 'DELETE'
    });
    if (!res.ok) throw new Error('Failed to delete task');
    tasks = tasks.filter(t => t.id !== id);
    renderTasks();
    updateStats();
    showToast('Task removed', 'info');
  } catch (err) {
    console.error(err);
    showToast('Failed to delete task', 'error');
  }
}

async function clearCompleted() {
  try {
    const res = await fetch('/api/tasks/clear-completed', {
      method: 'POST'
    });
    if (!res.ok) throw new Error('Failed to clear completed tasks');
    tasks = tasks.filter(t => !t.completed);
    renderTasks();
    updateStats();
    showToast('Completed tasks cleared', 'info');
  } catch (err) {
    console.error(err);
    showToast('Failed to clear tasks', 'error');
  }
}

// ==========================================
// Rendering Logic
// ==========================================

function renderTasks() {
  tasksList.innerHTML = '';

  let filtered = tasks.filter(task => {
    if (activeFilter === 'pending') return !task.completed;
    if (activeFilter === 'completed') return task.completed;
    return true;
  });

  if (searchQuery) {
    filtered = filtered.filter(task => 
      task.description.toLowerCase().includes(searchQuery)
    );
  }

  if (filtered.length === 0) {
    emptyState.classList.remove('hidden');
    if (searchQuery) {
      emptyTitle.textContent = 'No matching tasks';
      emptyDesc.textContent = `No tasks matched "${searchQuery}".`;
    } else if (activeFilter === 'completed') {
      emptyTitle.textContent = 'No completed tasks';
      emptyDesc.textContent = 'Finish tasks to see them marked as done here.';
    } else if (activeFilter === 'pending') {
      emptyTitle.textContent = 'No pending tasks';
      emptyDesc.textContent = 'Great job! You have completed all your tasks.';
    } else {
      emptyTitle.textContent = 'No tasks yet';
      emptyDesc.textContent = 'Type a task above and press Enter to start.';
    }
  } else {
    emptyState.classList.add('hidden');
    filtered.forEach((task) => {
      const taskEl = createTaskElement(task);
      tasksList.appendChild(taskEl);
    });
  }

  // Update clear completed button visibility
  const completedCount = tasks.filter(t => t.completed).length;
  clearCompletedBtn.classList.toggle('hidden', completedCount === 0);

  if (window.lucide) {
    lucide.createIcons();
  }
}

function createTaskElement(task) {
  const card = document.createElement('div');
  card.className = `task-item ${task.completed ? 'completed' : ''}`;
  card.dataset.id = task.id;

  card.innerHTML = `
    <div class="custom-checkbox" title="Toggle Completion">
      <i data-lucide="check"></i>
    </div>
    <div class="task-content">
      <span class="task-text">${escapeHtml(task.description)}</span>
      <div class="task-meta">
        <span class="task-date">
          <i data-lucide="clock"></i> ${task.created_at || 'Recently'}
        </span>
      </div>
    </div>
    <div class="task-actions">
      <button class="action-btn edit-btn" title="Edit Task">
        <i data-lucide="edit-3"></i>
      </button>
      <button class="action-btn delete-btn" title="Delete Task">
        <i data-lucide="trash"></i>
      </button>
    </div>
  `;

  // Checkbox toggle click
  const checkbox = card.querySelector('.custom-checkbox');
  checkbox.addEventListener('click', (e) => {
    e.stopPropagation();
    toggleTask(task.id);
  });

  // Edit button click
  const editBtn = card.querySelector('.edit-btn');
  const taskContent = card.querySelector('.task-content');
  const taskTextSpan = card.querySelector('.task-text');

  editBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    startInlineEditing(task, taskContent, taskTextSpan);
  });

  // Delete button click
  const deleteBtn = card.querySelector('.delete-btn');
  deleteBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    deleteTask(task.id);
  });

  return card;
}

function startInlineEditing(task, container, textSpan) {
  const currentText = task.description;
  const input = document.createElement('input');
  input.type = 'text';
  input.className = 'inline-edit-input';
  input.value = currentText;

  textSpan.replaceWith(input);
  input.focus();
  input.select();

  let isCommitted = false;

  const commitEdit = () => {
    if (isCommitted) return;
    isCommitted = true;
    const newText = input.value.trim();
    if (newText && newText !== currentText) {
      updateTaskDescription(task.id, newText);
    } else {
      renderTasks();
    }
  };

  input.addEventListener('blur', commitEdit);
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      commitEdit();
    } else if (e.key === 'Escape') {
      isCommitted = true;
      renderTasks();
    }
  });
}

// ==========================================
// Stats & Celebrations
// ==========================================

function updateStats() {
  const total = tasks.length;
  const completed = tasks.filter(t => t.completed).length;
  const pending = total - completed;

  statTotal.textContent = total;
  statPending.textContent = pending;
  statCompleted.textContent = completed;

  badgeAll.textContent = total;
  badgePending.textContent = pending;
  badgeCompleted.textContent = completed;

  const percent = total === 0 ? 0 : Math.round((completed / total) * 100);
  progressPercent.textContent = `${percent}%`;
  progressBar.style.width = `${percent}%`;
}

function checkAllCompletedCelebration() {
  const total = tasks.length;
  const completed = tasks.filter(t => t.completed).length;
  if (total > 0 && total === completed && window.confetti) {
    confetti({
      particleCount: 80,
      spread: 70,
      origin: { y: 0.6 }
    });
  }
}

// ==========================================
// Helpers
// ==========================================

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function showToast(message, type = 'info') {
  const container = document.getElementById('toast-container');
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `<span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(10px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 2500);
}

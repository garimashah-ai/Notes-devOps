/**
 * CloudNotes Frontend SPA Architecture & Controller
 * Course: ENSP461 DevOps & Automation Lab Capstone
 */

(() => {
    'use strict';

    // Application State Store
    const state = {
        token: localStorage.getItem('cloudnotes_jwt_token') || null,
        currentUser: null,
        notes: [],
        categories: [],
        activeCategory: 'all',
        searchQuery: '',
        showArchived: false,
        theme: localStorage.getItem('cloudnotes_theme') || 'dark',
        editingNoteId: null,
        pendingDeleteId: null,
        searchDebounceTimer: null
    };

    // DOM Elements Cache
    const DOM = {
        html: document.documentElement,
        themeToggleBtn: document.getElementById('theme-toggle-btn'),
        guestView: document.getElementById('guest-view'),
        appView: document.getElementById('app-view'),
        userNavProfile: document.getElementById('user-nav-profile'),
        navUsername: document.getElementById('nav-username'),
        navUserAvatar: document.getElementById('nav-user-avatar'),
        logoutBtn: document.getElementById('logout-btn'),
        healthPill: document.getElementById('health-status-pill'),

        // Auth
        tabLogin: document.getElementById('tab-login'),
        tabRegister: document.getElementById('tab-register'),
        loginForm: document.getElementById('login-form'),
        registerForm: document.getElementById('register-form'),
        quickFillDemoBtn: document.getElementById('quick-fill-demo-btn'),

        // Toolbar & Stats
        statTotalNotes: document.getElementById('stat-total-notes'),
        statPinnedNotes: document.getElementById('stat-pinned-notes'),
        statCategories: document.getElementById('stat-categories'),
        searchInput: document.getElementById('search-input'),
        clearSearchBtn: document.getElementById('clear-search-btn'),
        toggleArchivedBtn: document.getElementById('toggle-archived-btn'),
        archiveBtnText: document.getElementById('archive-btn-text'),
        createNoteBtn: document.getElementById('create-note-btn'),
        categoryChipsContainer: document.getElementById('category-chips-container'),

        // Grids & Sections
        notesSkeleton: document.getElementById('notes-skeleton'),
        emptyState: document.getElementById('empty-state'),
        emptyTitle: document.getElementById('empty-title'),
        emptySubtitle: document.getElementById('empty-subtitle'),
        emptyCreateBtn: document.getElementById('empty-create-btn'),
        pinnedSection: document.getElementById('pinned-section'),
        pinnedCountBadge: document.getElementById('pinned-count-badge'),
        pinnedNotesGrid: document.getElementById('pinned-notes-grid'),
        regularSectionHeader: document.getElementById('regular-section-header'),
        regularSectionTitle: document.getElementById('regular-section-title'),
        regularCountBadge: document.getElementById('regular-count-badge'),
        notesGrid: document.getElementById('notes-grid'),

        // Modals
        noteModal: document.getElementById('note-modal'),
        modalTitle: document.getElementById('modal-title'),
        modalCloseBtn: document.getElementById('modal-close-btn'),
        modalCancelBtn: document.getElementById('modal-cancel-btn'),
        noteForm: document.getElementById('note-form'),
        noteIdInput: document.getElementById('note-id'),
        noteTitleInput: document.getElementById('note-title-input'),
        noteCategoryInput: document.getElementById('note-category-input'),
        noteContentInput: document.getElementById('note-content-input'),
        notePinnedInput: document.getElementById('note-pinned-input'),
        categoriesDatalist: document.getElementById('categories-datalist'),

        // Delete Modal
        deleteModal: document.getElementById('delete-modal'),
        deleteNoteTitle: document.getElementById('delete-note-title'),
        deleteModalCloseBtn: document.getElementById('delete-modal-close-btn'),
        deleteCancelBtn: document.getElementById('delete-cancel-btn'),
        deleteConfirmBtn: document.getElementById('delete-confirm-btn'),

        // Toast
        toastContainer: document.getElementById('toast-container')
    };

    // ==========================================================================
    // Utility Helpers: Toast Notifications & API Wrapper
    // ==========================================================================

    function showToast(message, type = 'info', duration = 4000) {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;

        const iconMap = {
            success: '✅',
            error: '⚠️',
            info: 'ℹ️'
        };

        toast.innerHTML = `
            <span>${iconMap[type] || 'ℹ️'}</span>
            <div class="toast-message">${escapeHtml(message)}</div>
            <button class="toast-close" aria-label="Close notification">&times;</button>
        `;

        const closeBtn = toast.querySelector('.toast-close');
        closeBtn.addEventListener('click', () => toast.remove());

        DOM.toastContainer.appendChild(toast);

        setTimeout(() => {
            if (toast.parentElement) {
                toast.style.opacity = '0';
                toast.style.transform = 'translateX(20px)';
                setTimeout(() => toast.remove(), 250);
            }
        }, duration);
    }

    function escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    async function apiRequest(endpoint, options = {}) {
        const headers = {
            'Content-Type': 'application/json',
            ...(options.headers || {})
        };

        if (state.token) {
            headers['Authorization'] = `Bearer ${state.token}`;
        }

        try {
            const response = await fetch(endpoint, { ...options, headers });
            const data = await response.json().catch(() => ({}));

            if (response.status === 401 && !endpoint.includes('/api/auth/login')) {
                // Token expired or invalid
                handleLogout('Your session has expired. Please sign in again.');
                throw new Error(data.error || 'Unauthorized session');
            }

            if (!response.ok) {
                const err = new Error(data.error || `HTTP error ${response.status}`);
                err.status = response.status;
                err.details = data.details;
                throw err;
            }

            return data;
        } catch (error) {
            console.error(`API Error on ${endpoint}:`, error);
            throw error;
        }
    }

    // ==========================================================================
    // Theme Management
    // ==========================================================================

    function initTheme() {
        DOM.html.setAttribute('data-theme', state.theme);
        DOM.themeToggleBtn.addEventListener('click', () => {
            state.theme = state.theme === 'dark' ? 'light' : 'dark';
            DOM.html.setAttribute('data-theme', state.theme);
            localStorage.setItem('cloudnotes_theme', state.theme);
        });
    }

    // ==========================================================================
    // Health Check Probe (Kubernetes Pod / Container Status)
    // ==========================================================================

    async function probeHealth() {
        try {
            const data = await apiRequest('/health');
            if (data.status === 'healthy') {
                DOM.healthPill.innerHTML = `
                    <span class="status-dot"></span>
                    <span class="status-label">Cluster: Live (v${data.version})</span>
                `;
            } else {
                DOM.healthPill.innerHTML = `
                    <span class="status-dot" style="background-color: var(--amber);"></span>
                    <span class="status-label">Cluster: Degraded</span>
                `;
            }
        } catch (err) {
            DOM.healthPill.innerHTML = `
                <span class="status-dot" style="background-color: var(--rose);"></span>
                <span class="status-label">Cluster: Offline</span>
            `;
        }
    }

    // ==========================================================================
    // Authentication Controllers
    // ==========================================================================

    function switchAuthTab(target) {
        if (target === 'login') {
            DOM.tabLogin.classList.add('active');
            DOM.tabRegister.classList.remove('active');
            DOM.loginForm.classList.remove('hidden');
            DOM.registerForm.classList.add('hidden');
        } else {
            DOM.tabRegister.classList.add('active');
            DOM.tabLogin.classList.remove('active');
            DOM.registerForm.classList.remove('hidden');
            DOM.loginForm.classList.add('hidden');
        }
        clearAuthErrors();
    }

    function clearAuthErrors() {
        document.querySelectorAll('.input-error').forEach(el => el.textContent = '');
        document.querySelectorAll('.form-input').forEach(el => el.classList.remove('is-invalid'));
    }

    async function handleLogin(e) {
        e.preventDefault();
        clearAuthErrors();

        const usernameInput = document.getElementById('login-username');
        const passwordInput = document.getElementById('login-password');
        const submitBtn = document.getElementById('login-submit-btn');

        const username = usernameInput.value.trim();
        const password = passwordInput.value;

        if (!username) {
            showInputError('login-username', 'Username or email is required.');
            return;
        }
        if (!password) {
            showInputError('login-password', 'Password is required.');
            return;
        }

        setButtonLoading(submitBtn, true);

        try {
            const data = await apiRequest('/api/auth/login', {
                method: 'POST',
                body: JSON.stringify({ username, password })
            });

            setSession(data.token, data.user);
            showToast(`Welcome back, ${data.user.username}!`, 'success');
        } catch (error) {
            showToast(error.message || 'Login failed. Please check your credentials.', 'error');
            showInputError('login-password', error.message);
        } finally {
            setButtonLoading(submitBtn, false);
        }
    }

    async function handleRegister(e) {
        e.preventDefault();
        clearAuthErrors();

        const usernameInput = document.getElementById('reg-username');
        const emailInput = document.getElementById('reg-email');
        const passwordInput = document.getElementById('reg-password');
        const submitBtn = document.getElementById('register-submit-btn');

        const username = usernameInput.value.trim();
        const email = emailInput.value.trim();
        const password = passwordInput.value;

        let hasError = false;
        if (!username || username.length < 3) {
            showInputError('reg-username', 'Username must be at least 3 characters.');
            hasError = true;
        }
        if (!email || !email.includes('@')) {
            showInputError('reg-email', 'Please enter a valid email address.');
            hasError = true;
        }
        if (!password || password.length < 6) {
            showInputError('reg-password', 'Password must be at least 6 characters.');
            hasError = true;
        }

        if (hasError) return;

        setButtonLoading(submitBtn, true);

        try {
            const data = await apiRequest('/api/auth/register', {
                method: 'POST',
                body: JSON.stringify({ username, email, password })
            });

            setSession(data.token, data.user);
            showToast('Account created successfully! Welcome to CloudNotes.', 'success');
        } catch (error) {
            if (error.details) {
                Object.entries(error.details).forEach(([field, msg]) => {
                    showInputError(`reg-${field}`, msg);
                });
            } else {
                showToast(error.message || 'Registration failed.', 'error');
            }
        } finally {
            setButtonLoading(submitBtn, false);
        }
    }

    function showInputError(inputId, message) {
        const input = document.getElementById(inputId);
        const errorSpan = document.getElementById(`${inputId}-error`);
        if (input) input.classList.add('is-invalid');
        if (errorSpan) errorSpan.textContent = message;
    }

    function setButtonLoading(btn, isLoading) {
        const text = btn.querySelector('.btn-text');
        const spinner = btn.querySelector('.spinner');
        if (isLoading) {
            btn.disabled = true;
            if (text) text.classList.add('hidden');
            if (spinner) spinner.classList.remove('hidden');
        } else {
            btn.disabled = false;
            if (text) text.classList.remove('hidden');
            if (spinner) spinner.classList.add('hidden');
        }
    }

    function setSession(token, user) {
        state.token = token;
        state.currentUser = user;
        localStorage.setItem('cloudnotes_jwt_token', token);
        updateViewMode();
        fetchNotes();
        fetchStats();
    }

    function handleLogout(notificationMessage = 'Signed out successfully.') {
        state.token = null;
        state.currentUser = null;
        state.notes = [];
        localStorage.removeItem('cloudnotes_jwt_token');
        updateViewMode();
        if (notificationMessage) showToast(notificationMessage, 'info');
    }

    async function checkExistingSession() {
        if (!state.token) {
            updateViewMode();
            return;
        }

        try {
            const data = await apiRequest('/api/auth/me');
            state.currentUser = data.user;
            updateViewMode();
            fetchNotes();
            fetchStats();
        } catch (err) {
            handleLogout(null);
        }
    }

    function updateViewMode() {
        if (state.token && state.currentUser) {
            DOM.guestView.classList.add('hidden');
            DOM.appView.classList.remove('hidden');
            DOM.userNavProfile.classList.remove('hidden');
            DOM.navUsername.textContent = state.currentUser.username;
            DOM.navUserAvatar.textContent = state.currentUser.username.charAt(0).toUpperCase();
        } else {
            DOM.guestView.classList.remove('hidden');
            DOM.appView.classList.add('hidden');
            DOM.userNavProfile.classList.add('hidden');
        }
    }

    // ==========================================================================
    // Notes CRUD & Filtering
    // ==========================================================================

    async function fetchNotes() {
        DOM.notesSkeleton.classList.remove('hidden');
        DOM.notesGrid.innerHTML = '';
        DOM.pinnedNotesGrid.innerHTML = '';

        try {
            const params = new URLSearchParams();
            if (state.searchQuery) params.append('search', state.searchQuery);
            if (state.activeCategory && state.activeCategory !== 'all') params.append('category', state.activeCategory);
            params.append('archived', state.showArchived ? 'true' : 'false');

            const data = await apiRequest(`/api/notes?${params.toString()}`);
            state.notes = data.notes || [];

            renderNotes();
            renderCategoryChips();
        } catch (err) {
            showToast('Failed to load notes: ' + err.message, 'error');
        } finally {
            DOM.notesSkeleton.classList.add('hidden');
        }
    }

    async function fetchStats() {
        try {
            const data = await apiRequest('/api/notes/stats');
            const stats = data.stats;
            DOM.statTotalNotes.textContent = stats.total_notes;
            DOM.statPinnedNotes.textContent = stats.pinned_notes;
            DOM.statCategories.textContent = stats.categories_count;
        } catch (err) {
            console.error('Failed to update stats:', err);
        }
    }

    function renderNotes() {
        const pinnedNotes = state.notes.filter(n => n.is_pinned && !n.is_archived);
        const regularNotes = state.showArchived
            ? state.notes
            : state.notes.filter(n => !n.is_pinned);

        // Update Section Headers
        if (state.showArchived) {
            DOM.pinnedSection.classList.add('hidden');
            DOM.regularSectionTitle.textContent = 'Archived Notes';
            DOM.archiveBtnText.textContent = 'Active Notes';
        } else {
            DOM.archiveBtnText.textContent = 'Archive';
            if (pinnedNotes.length > 0) {
                DOM.pinnedSection.classList.remove('hidden');
                DOM.pinnedCountBadge.textContent = pinnedNotes.length;
                DOM.regularSectionTitle.textContent = 'Other Notes';
            } else {
                DOM.pinnedSection.classList.add('hidden');
                DOM.regularSectionTitle.textContent = 'All Notes';
            }
        }

        DOM.regularCountBadge.textContent = regularNotes.length;

        // Render Grids
        DOM.pinnedNotesGrid.innerHTML = pinnedNotes.map(createNoteCardHtml).join('');
        DOM.notesGrid.innerHTML = regularNotes.map(createNoteCardHtml).join('');

        // Handle Empty State
        if (state.notes.length === 0) {
            DOM.emptyState.classList.remove('hidden');
            if (state.searchQuery) {
                DOM.emptyTitle.textContent = 'No matching notes found';
                DOM.emptySubtitle.textContent = `No notes match "${escapeHtml(state.searchQuery)}". Try clearing your search or category filter.`;
            } else if (state.showArchived) {
                DOM.emptyTitle.textContent = 'Archive is empty';
                DOM.emptySubtitle.textContent = 'Notes you archive to clear your workspace will appear here.';
            } else {
                DOM.emptyTitle.textContent = 'Your workspace is empty';
                DOM.emptySubtitle.textContent = 'Create your first note to begin building your cloud-native knowledge base.';
            }
        } else {
            DOM.emptyState.classList.add('hidden');
        }

        attachNoteCardEventListeners();
    }

    function createNoteCardHtml(note) {
        const formattedDate = new Date(note.updated_at || note.created_at).toLocaleDateString(undefined, {
            month: 'short',
            day: 'numeric',
            year: 'numeric'
        });

        const accentColor = note.color || '#6366f1';

        return `
            <div class="note-card" data-id="${note.id}" style="border-top-color: ${accentColor};">
                <div>
                    <div class="note-card-header">
                        <h4 class="note-title">${escapeHtml(note.title)}</h4>
                        <div class="note-actions">
                            <button class="note-action-btn pin-btn ${note.is_pinned ? 'pinned' : ''}" data-id="${note.id}" title="${note.is_pinned ? 'Unpin' : 'Pin to top'}">
                                📌
                            </button>
                            <button class="note-action-btn edit-btn" data-id="${note.id}" title="Edit Note">
                                ✏️
                            </button>
                            <button class="note-action-btn archive-btn" data-id="${note.id}" title="${note.is_archived ? 'Restore' : 'Archive'}">
                                📦
                            </button>
                            <button class="note-action-btn delete-btn" data-id="${note.id}" title="Delete Note">
                                🗑️
                            </button>
                        </div>
                    </div>
                    <div class="note-body">${escapeHtml(note.content)}</div>
                </div>
                <div class="note-card-footer">
                    <span class="note-category-tag">${escapeHtml(note.category || 'General')}</span>
                    <span class="note-date">${formattedDate}</span>
                </div>
            </div>
        `;
    }

    function attachNoteCardEventListeners() {
        // Pin Button
        document.querySelectorAll('.pin-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                e.stopPropagation();
                const id = btn.getAttribute('data-id');
                const note = state.notes.find(n => n.id === parseInt(id));
                if (!note) return;
                try {
                    await apiRequest(`/api/notes/${id}`, {
                        method: 'PUT',
                        body: JSON.stringify({ is_pinned: !note.is_pinned })
                    });
                    showToast(note.is_pinned ? 'Note unpinned.' : 'Note pinned to top.', 'info');
                    fetchNotes();
                    fetchStats();
                } catch (err) {
                    showToast('Failed to toggle pin: ' + err.message, 'error');
                }
            });
        });

        // Archive Button
        document.querySelectorAll('.archive-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                e.stopPropagation();
                const id = btn.getAttribute('data-id');
                const note = state.notes.find(n => n.id === parseInt(id));
                if (!note) return;
                try {
                    await apiRequest(`/api/notes/${id}`, {
                        method: 'PUT',
                        body: JSON.stringify({ is_archived: !note.is_archived })
                    });
                    showToast(note.is_archived ? 'Note restored to workspace.' : 'Note archived.', 'success');
                    fetchNotes();
                    fetchStats();
                } catch (err) {
                    showToast('Failed to toggle archive: ' + err.message, 'error');
                }
            });
        });

        // Edit Button
        document.querySelectorAll('.edit-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                const id = parseInt(btn.getAttribute('data-id'));
                openEditModal(id);
            });
        });

        // Delete Button
        document.querySelectorAll('.delete-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                const id = parseInt(btn.getAttribute('data-id'));
                const note = state.notes.find(n => n.id === id);
                if (note) {
                    openDeleteModal(note);
                }
            });
        });

        // Card Click opens edit
        document.querySelectorAll('.note-card').forEach(card => {
            card.addEventListener('click', (e) => {
                if (e.target.closest('.note-actions')) return;
                const id = parseInt(card.getAttribute('data-id'));
                openEditModal(id);
            });
        });
    }

    async function renderCategoryChips() {
        try {
            const data = await apiRequest('/api/notes/categories');
            const categories = data.categories || [];

            // Update datalist for modal input
            DOM.categoriesDatalist.innerHTML = categories.map(c => `<option value="${escapeHtml(c)}">`).join('');

            // Build chips
            const allChip = `<button class="category-chip ${state.activeCategory === 'all' ? 'active' : ''}" data-category="all">All Notes</button>`;
            const catChips = categories.map(cat => `
                <button class="category-chip ${state.activeCategory === cat ? 'active' : ''}" data-category="${escapeHtml(cat)}">
                    ${escapeHtml(cat)}
                </button>
            `).join('');

            DOM.categoryChipsContainer.innerHTML = allChip + catChips;

            DOM.categoryChipsContainer.querySelectorAll('.category-chip').forEach(chip => {
                chip.addEventListener('click', () => {
                    state.activeCategory = chip.getAttribute('data-category');
                    renderCategoryChips();
                    fetchNotes();
                });
            });
        } catch (err) {
            console.error('Failed to render categories:', err);
        }
    }

    // ==========================================================================
    // Modals: Create / Edit / Delete Note
    // ==========================================================================

    function openCreateModal() {
        state.editingNoteId = null;
        DOM.modalTitle.textContent = 'Create New Note';
        DOM.noteIdInput.value = '';
        DOM.noteTitleInput.value = '';
        DOM.noteContentInput.value = '';
        DOM.noteCategoryInput.value = '';
        DOM.notePinnedInput.checked = false;

        // Reset radio color
        const defaultColorRadio = document.querySelector('input[name="note-color"][value="#6366f1"]');
        if (defaultColorRadio) defaultColorRadio.checked = true;

        document.getElementById('note-title-error').textContent = '';
        DOM.noteTitleInput.classList.remove('is-invalid');

        DOM.noteModal.classList.remove('hidden');
        DOM.noteTitleInput.focus();
    }

    function openEditModal(noteId) {
        const note = state.notes.find(n => n.id === noteId);
        if (!note) return;

        state.editingNoteId = note.id;
        DOM.modalTitle.textContent = 'Edit Note';
        DOM.noteIdInput.value = note.id;
        DOM.noteTitleInput.value = note.title;
        DOM.noteContentInput.value = note.content || '';
        DOM.noteCategoryInput.value = note.category || 'General';
        DOM.notePinnedInput.checked = !!note.is_pinned;

        // Select color radio
        const colorRadio = document.querySelector(`input[name="note-color"][value="${note.color}"]`);
        if (colorRadio) {
            colorRadio.checked = true;
        }

        document.getElementById('note-title-error').textContent = '';
        DOM.noteTitleInput.classList.remove('is-invalid');

        DOM.noteModal.classList.remove('hidden');
        DOM.noteTitleInput.focus();
    }

    function closeNoteModal() {
        DOM.noteModal.classList.add('hidden');
    }

    async function handleSaveNote(e) {
        e.preventDefault();
        const title = DOM.noteTitleInput.value.trim();
        const content = DOM.noteContentInput.value.trim();
        const category = DOM.noteCategoryInput.value.trim() || 'General';
        const is_pinned = DOM.notePinnedInput.checked;
        const colorRadio = document.querySelector('input[name="note-color"]:checked');
        const color = colorRadio ? colorRadio.value : '#6366f1';

        if (!title) {
            document.getElementById('note-title-error').textContent = 'Title is required.';
            DOM.noteTitleInput.classList.add('is-invalid');
            DOM.noteTitleInput.focus();
            return;
        }

        const saveBtn = document.getElementById('modal-save-btn');
        setButtonLoading(saveBtn, true);

        try {
            if (state.editingNoteId) {
                // Update
                await apiRequest(`/api/notes/${state.editingNoteId}`, {
                    method: 'PUT',
                    body: JSON.stringify({ title, content, category, color, is_pinned })
                });
                showToast('Note updated successfully!', 'success');
            } else {
                // Create
                await apiRequest('/api/notes', {
                    method: 'POST',
                    body: JSON.stringify({ title, content, category, color, is_pinned })
                });
                showToast('Note created successfully!', 'success');
            }

            closeNoteModal();
            fetchNotes();
            fetchStats();
        } catch (err) {
            showToast('Failed to save note: ' + err.message, 'error');
        } finally {
            setButtonLoading(saveBtn, false);
        }
    }

    function openDeleteModal(note) {
        state.pendingDeleteId = note.id;
        DOM.deleteNoteTitle.textContent = `"${note.title}"`;
        DOM.deleteModal.classList.remove('hidden');
    }

    function closeDeleteModal() {
        state.pendingDeleteId = null;
        DOM.deleteModal.classList.add('hidden');
    }

    async function handleConfirmDelete() {
        if (!state.pendingDeleteId) return;

        try {
            await apiRequest(`/api/notes/${state.pendingDeleteId}`, {
                method: 'DELETE'
            });
            showToast('Note deleted permanently.', 'info');
            closeDeleteModal();
            fetchNotes();
            fetchStats();
        } catch (err) {
            showToast('Failed to delete note: ' + err.message, 'error');
        }
    }

    // ==========================================================================
    // Event Listeners & Initialization
    // ==========================================================================

    function setupEventListeners() {
        // Theme
        initTheme();

        // Auth Tabs
        DOM.tabLogin.addEventListener('click', () => switchAuthTab('login'));
        DOM.tabRegister.addEventListener('click', () => switchAuthTab('register'));

        // Auth Forms
        DOM.loginForm.addEventListener('submit', handleLogin);
        DOM.registerForm.addEventListener('submit', handleRegister);
        DOM.logoutBtn.addEventListener('click', () => handleLogout());

        // Password Show/Hide Toggle
        document.querySelectorAll('.password-toggle-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const input = btn.previousElementSibling;
                if (input.type === 'password') {
                    input.type = 'text';
                    btn.textContent = '🔒';
                } else {
                    input.type = 'password';
                    btn.textContent = '👁️';
                }
            });
        });

        // Quick Demo Fill Button (Evaluator convenience)
        DOM.quickFillDemoBtn.addEventListener('click', () => {
            document.getElementById('login-username').value = 'devops_student';
            document.getElementById('login-password').value = 'Capstone2026!';
            showToast('Demo credentials populated. Click "Sign In" or "Create Account".', 'info');
        });

        // Toolbar Search
        DOM.searchInput.addEventListener('input', (e) => {
            const query = e.target.value;
            DOM.clearSearchBtn.classList.toggle('hidden', !query);

            clearTimeout(state.searchDebounceTimer);
            state.searchDebounceTimer = setTimeout(() => {
                state.searchQuery = query;
                fetchNotes();
            }, 250);
        });

        DOM.clearSearchBtn.addEventListener('click', () => {
            DOM.searchInput.value = '';
            DOM.clearSearchBtn.classList.add('hidden');
            state.searchQuery = '';
            fetchNotes();
        });

        // Archive Toggle Button
        DOM.toggleArchivedBtn.addEventListener('click', () => {
            state.showArchived = !state.showArchived;
            DOM.toggleArchivedBtn.classList.toggle('btn-primary', state.showArchived);
            fetchNotes();
        });

        // Note Modal
        DOM.createNoteBtn.addEventListener('click', openCreateModal);
        DOM.emptyCreateBtn.addEventListener('click', openCreateModal);
        DOM.modalCloseBtn.addEventListener('click', closeNoteModal);
        DOM.modalCancelBtn.addEventListener('click', closeNoteModal);
        DOM.noteForm.addEventListener('submit', handleSaveNote);

        // Delete Modal
        DOM.deleteModalCloseBtn.addEventListener('click', closeDeleteModal);
        DOM.deleteCancelBtn.addEventListener('click', closeDeleteModal);
        DOM.deleteConfirmBtn.addEventListener('click', handleConfirmDelete);

        // Close modal on escape or background click
        window.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                closeNoteModal();
                closeDeleteModal();
            } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'n') {
                if (state.token) {
                    e.preventDefault();
                    openCreateModal();
                }
            } else if (e.key === '/' && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'TEXTAREA') {
                if (state.token) {
                    e.preventDefault();
                    DOM.searchInput.focus();
                }
            }
        });

        DOM.noteModal.addEventListener('click', (e) => {
            if (e.target === DOM.noteModal) closeNoteModal();
        });
        DOM.deleteModal.addEventListener('click', (e) => {
            if (e.target === DOM.deleteModal) closeDeleteModal();
        });
    }

    // Startup Execution
    setupEventListeners();
    probeHealth();
    setInterval(probeHealth, 30000); // Probe every 30s
    checkExistingSession();

})();

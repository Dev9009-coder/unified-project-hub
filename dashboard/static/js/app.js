// Universal Data Manager JavaScript

class DataManager {
    constructor() {
        this.apiBase = 'api';
        this.currentTable = null;
        this.currentEditRecord = null;
        this.activeCharts = [];
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadTables();
    }

    bindEvents() {
        // Header actions
        document.getElementById('createTableBtn').addEventListener('click', () => this.showCreateTableModal());
        document.getElementById('importDataBtn').addEventListener('click', () => this.importData());
        document.getElementById('refreshTablesBtn').addEventListener('click', () => this.loadTables());

        // Create table modal
        document.getElementById('createTableForm').addEventListener('submit', (e) => this.handleCreateTable(e));
        document.getElementById('addFieldBtn').addEventListener('click', () => this.addFieldDefinition());
        document.getElementById('cancelCreateTable').addEventListener('click', () => this.hideModal('createTableModal'));

        // Record modal
        document.getElementById('recordForm').addEventListener('submit', (e) => this.handleSaveRecord(e));
        document.getElementById('cancelRecord').addEventListener('click', () => this.hideModal('recordModal'));

        // Analytics modal
        document.getElementById('closeAnalytics').addEventListener('click', () => this.hideModal('analyticsModal'));

        // Modal close buttons
        document.querySelectorAll('.modal-close').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const modal = e.target.closest('.modal');
                this.hideModal(modal.id);
            });
        });

        // Click outside modal to close
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('modal')) {
                this.hideModal(e.target.id);
            }
        });

        // Field removal
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('btn-remove-field') || e.target.closest('.btn-remove-field')) {
                e.preventDefault();
                const fieldDefinition = e.target.closest('.field-definition');
                if (document.querySelectorAll('.field-definition').length > 1) {
                    fieldDefinition.remove();
                }
            }
        });
    }

    async loadTables() {
        try {
            const response = await fetch(`${this.apiBase}/tables`);
            const tables = await response.json();
            this.renderTableList(tables);
        } catch (error) {
            this.showNotification('Failed to load tables', 'error');
            console.error('Error loading tables:', error);
        }
    }

    renderTableList(tables) {
        const tableList = document.getElementById('tableList');

        if (tables.length === 0) {
            tableList.innerHTML = `
                <div class="no-tables">
                    <i class="fas fa-table"></i>
                    <p>No tables found</p>
                    <small>Create your first table to get started</small>
                </div>
            `;
            return;
        }

        tableList.innerHTML = tables.map(table => `
            <div class="table-item" data-table="${table}">
                <div class="table-item-info">
                    <h4>${table}</h4>
                    <p>Click to view data</p>
                </div>
                <div class="table-actions">
                    <button class="btn-icon" onclick="dataManager.showAnalytics('${table}')" title="Analytics">
                        <i class="fas fa-chart-bar"></i>
                    </button>
                    <button class="btn-icon" onclick="dataManager.exportTable('${table}')" title="Export">
                        <i class="fas fa-download"></i>
                    </button>
                </div>
            </div>
        `).join('');

        // Bind table item clicks
        document.querySelectorAll('.table-item').forEach(item => {
            item.addEventListener('click', (e) => {
                if (!e.target.closest('.table-actions')) {
                    const tableName = item.dataset.table;
                    this.loadTable(tableName);
                    this.setActiveTable(item);
                }
            });
        });
    }

    setActiveTable(tableItem) {
        document.querySelectorAll('.table-item').forEach(item => item.classList.remove('active'));
        tableItem.classList.add('active');
    }

    async loadTable(tableName) {
        try {
            this.currentTable = tableName;
            const response = await fetch(`${this.apiBase}/table/${tableName}`);
            const tableData = await response.json();

            if (tableData.error) {
                this.showNotification(tableData.error, 'error');
                return;
            }

            this.renderTableContent(tableName, tableData);
        } catch (error) {
            this.showNotification('Failed to load table data', 'error');
            console.error('Error loading table:', error);
        }
    }

    renderTableContent(tableName, tableData) {
        const contentArea = document.getElementById('contentArea');
        const { schema, data } = tableData;

        const fields = Object.keys(schema);
        const searchBar = this.createSearchBar();

        contentArea.innerHTML = `
            <div class="table-content">
                <div class="table-header">
                    <div class="table-title">
                        <i class="fas fa-table"></i>
                        <h2>${tableName}</h2>
                        <span class="badge">${data.length} records</span>
                    </div>
                    <div class="table-actions-header">
                        <button class="btn btn-primary" onclick="dataManager.showAddRecordModal('${tableName}', ${JSON.stringify(schema).replace(/"/g, '&quot;')})">
                            <i class="fas fa-plus"></i> Add Record
                        </button>
                        <button class="btn btn-secondary" onclick="dataManager.showAnalytics('${tableName}')">
                            <i class="fas fa-chart-bar"></i> Analytics
                        </button>
                        <button class="btn btn-outline" onclick="dataManager.exportTable('${tableName}')">
                            <i class="fas fa-download"></i> Export
                        </button>
                    </div>
                </div>
                ${searchBar}
                <div class="data-table-container">
                    ${this.createDataTable(fields, data, schema)}
                </div>
            </div>
        `;

        this.bindSearchEvents();
    }

    createSearchBar() {
        return `
            <div class="search-filter-bar">
                <div class="search-box">
                    <i class="fas fa-search"></i>
                    <input type="text" id="searchInput" placeholder="Search records...">
                </div>
                <button class="btn btn-outline btn-sm" id="clearSearch">
                    <i class="fas fa-times"></i> Clear
                </button>
            </div>
        `;
    }

    createDataTable(fields, data, schema) {
        if (data.length === 0) {
            return `
                <div class="no-data">
                    <i class="fas fa-inbox"></i>
                    <p>No records found</p>
                    <small>Add your first record to get started</small>
                </div>
            `;
        }

        const headers = fields.map(field => `<th>${field}</th>`).join('');
        const rows = data.map(record => {
            const cells = fields.map(field => {
                let value = record[field] || '';
                if (typeof value === 'object') {
                    value = JSON.stringify(value);
                }
                return `<td>${this.escapeHtml(String(value))}</td>`;
            }).join('');

            return `
                <tr>
                    ${cells}
                    <td class="actions">
                        <button class="btn-icon btn-sm" onclick="dataManager.editRecord(${record._id})" title="Edit">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn-icon btn-sm" onclick="dataManager.deleteRecord(${record._id})" title="Delete">
                            <i class="fas fa-trash"></i>
                        </button>
                    </td>
                </tr>
            `;
        }).join('');

        return `
            <table class="data-table">
                <thead>
                    <tr>
                        ${headers}
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody id="tableBody">
                    ${rows}
                </tbody>
            </table>
        `;
    }

    bindSearchEvents() {
        const searchInput = document.getElementById('searchInput');
        const clearSearch = document.getElementById('clearSearch');

        if (searchInput) {
            searchInput.addEventListener('input', (e) => this.filterTable(e.target.value));
        }

        if (clearSearch) {
            clearSearch.addEventListener('click', () => {
                searchInput.value = '';
                this.filterTable('');
            });
        }
    }

    filterTable(searchTerm) {
        const rows = document.querySelectorAll('#tableBody tr');
        const term = searchTerm.toLowerCase();

        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            row.style.display = text.includes(term) ? '' : 'none';
        });
    }

    showCreateTableModal() {
        this.showModal('createTableModal');
        // Reset form
        document.getElementById('createTableForm').reset();
        const fieldsContainer = document.getElementById('fieldsContainer');
        fieldsContainer.innerHTML = this.createFieldDefinition();
    }

    createFieldDefinition() {
        return `
            <div class="field-definition">
                <input type="text" placeholder="Field Name" class="field-name" required>
                <select class="field-type">
                    <option value="text">Text</option>
                    <option value="number">Number</option>
                    <option value="date">Date</option>
                    <option value="boolean">Boolean</option>
                    <option value="email">Email</option>
                    <option value="url">URL</option>
                    <option value="textarea">Long Text</option>
                </select>
                <button type="button" class="btn-remove-field">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        `;
    }

    addFieldDefinition() {
        const fieldsContainer = document.getElementById('fieldsContainer');
        fieldsContainer.insertAdjacentHTML('beforeend', this.createFieldDefinition());
    }

    async handleCreateTable(e) {
        e.preventDefault();

        const tableName = document.getElementById('tableName').value.trim();
        const fieldDefinitions = document.querySelectorAll('.field-definition');

        const schema = {};
        let isValid = true;

        fieldDefinitions.forEach(def => {
            const nameInput = def.querySelector('.field-name');
            const typeSelect = def.querySelector('.field-type');
            const name = nameInput.value.trim();
            const type = typeSelect.value;

            if (!name) {
                isValid = false;
                nameInput.classList.add('error');
            } else {
                nameInput.classList.remove('error');
                schema[name] = { type, required: true };
            }
        });

        if (!isValid) {
            this.showNotification('Please fill in all field names', 'error');
            return;
        }

        try {
            const response = await fetch(`${this.apiBase}/table/${tableName}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ schema })
            });

            const result = await response.json();

            if (result.error) {
                this.showNotification(result.error, 'error');
                return;
            }

            this.showNotification('Table created successfully!', 'success');
            this.hideModal('createTableModal');
            this.loadTables();
        } catch (error) {
            this.showNotification('Failed to create table', 'error');
            console.error('Error creating table:', error);
        }
    }

    showAddRecordModal(tableName, schema) {
        this.currentEditRecord = null;
        this.renderRecordModal(tableName, schema);
        document.getElementById('recordModalTitle').textContent = 'Add Record';
        document.getElementById('saveRecord').innerHTML = '<i class="fas fa-save"></i> Save Record';
        this.showModal('recordModal');
    }

    async editRecord(recordId) {
        if (!this.currentTable) return;

        try {
            const response = await fetch(`${this.apiBase}/table/${this.currentTable}`);
            const tableData = await response.json();
            const record = tableData.data.find(r => r._id === recordId);

            if (record) {
                this.currentEditRecord = record;
                this.renderRecordModal(this.currentTable, tableData.schema, record);
                document.getElementById('recordModalTitle').textContent = 'Edit Record';
                document.getElementById('saveRecord').innerHTML = '<i class="fas fa-save"></i> Update Record';
                this.showModal('recordModal');
            }
        } catch (error) {
            this.showNotification('Failed to load record', 'error');
            console.error('Error loading record:', error);
        }
    }

    renderRecordModal(tableName, schema, record = null) {
        const recordFields = document.getElementById('recordFields');
        const fields = Object.keys(schema);

        recordFields.innerHTML = fields.map(field => {
            const fieldType = schema[field].type;
            const value = record ? (record[field] || '') : '';

            return `
                <div class="form-group">
                    <label for="${field}">${field} *</label>
                    ${this.createFormInput(field, fieldType, value)}
                </div>
            `;
        }).join('');
    }

    createFormInput(fieldName, fieldType, value = '') {
        const escapedValue = this.escapeHtml(String(value));

        switch (fieldType) {
            case 'textarea':
                return `<textarea id="${fieldName}" name="${fieldName}" rows="4" required>${escapedValue}</textarea>`;
            case 'boolean':
                return `
                    <select id="${fieldName}" name="${fieldName}" required>
                        <option value="">Select...</option>
                        <option value="true" ${value === 'true' ? 'selected' : ''}>Yes</option>
                        <option value="false" ${value === 'false' ? 'selected' : ''}>No</option>
                    </select>
                `;
            case 'date':
                return `<input type="date" id="${fieldName}" name="${fieldName}" value="${escapedValue}" required>`;
            case 'number':
                return `<input type="number" id="${fieldName}" name="${fieldName}" value="${escapedValue}" required>`;
            case 'email':
                return `<input type="email" id="${fieldName}" name="${fieldName}" value="${escapedValue}" required>`;
            case 'url':
                return `<input type="url" id="${fieldName}" name="${fieldName}" value="${escapedValue}" required>`;
            default:
                return `<input type="text" id="${fieldName}" name="${fieldName}" value="${escapedValue}" required>`;
        }
    }

    async handleSaveRecord(e) {
        e.preventDefault();

        if (!this.currentTable) return;

        const formData = new FormData(e.target);
        const record = {};

        for (const [key, value] of formData.entries()) {
            record[key] = value;
        }

        try {
            let response;
            if (this.currentEditRecord) {
                // Update existing record
                response = await fetch(`${this.apiBase}/table/${this.currentTable}/records/${this.currentEditRecord._id}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(record)
                });
            } else {
                // Add new record
                response = await fetch(`${this.apiBase}/table/${this.currentTable}/records`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(record)
                });
            }

            const result = await response.json();

            if (result.error) {
                this.showNotification(result.error, 'error');
                return;
            }

            this.showNotification(this.currentEditRecord ? 'Record updated!' : 'Record added!', 'success');
            this.hideModal('recordModal');
            this.loadTable(this.currentTable);
        } catch (error) {
            this.showNotification('Failed to save record', 'error');
            console.error('Error saving record:', error);
        }
    }

    async deleteRecord(recordId) {
        if (!this.currentTable) return;

        if (!confirm('Are you sure you want to delete this record?')) return;

        try {
            const response = await fetch(`${this.apiBase}/table/${this.currentTable}/records/${recordId}`, {
                method: 'DELETE'
            });

            const result = await response.json();

            if (result.error) {
                this.showNotification(result.error, 'error');
                return;
            }

            this.showNotification('Record deleted!', 'success');
            this.loadTable(this.currentTable);
        } catch (error) {
            this.showNotification('Failed to delete record', 'error');
            console.error('Error deleting record:', error);
        }
    }

    async showAnalytics(tableName) {
        try {
            const [analyticsRes, tableRes] = await Promise.all([
                fetch(`${this.apiBase}/analytics/${tableName}`),
                fetch(`${this.apiBase}/table/${tableName}`)
            ]);

            const analyticsResult = await analyticsRes.json();
            const tableResult = await tableRes.json();

            if (analyticsResult.error) {
                this.showNotification(analyticsResult.error, 'error');
                return;
            }

            if (tableResult.error) {
                this.showNotification(tableResult.error, 'error');
                return;
            }

            this.renderAnalytics(tableName, analyticsResult.analytics, tableResult.data || []);
            this.showModal('analyticsModal');
        } catch (error) {
            this.showNotification('Failed to load analytics', 'error');
            console.error('Error loading analytics:', error);
        }
    }

    renderAnalytics(tableName, analytics, tableData = []) {
        document.getElementById('analyticsModalTitle').textContent = tableName + ' Analytics';
        const analyticsContent = document.getElementById('analyticsContent');
        this.destroyCharts();

        const numericFields = Object.keys(analytics.numeric_stats || {});
        const categoricalFields = Object.keys(analytics.categorical_stats || {});

        // ── Stats Summary Section ───────────────────────────────────────────
        let html = `
            <div class="analytics-summary-bar" style="display:flex;gap:1rem;flex-wrap:wrap;margin-bottom:1.5rem;">
                <div class="analytics-stat-chip" style="background:#ede9fe;color:#5b21b6;padding:0.6rem 1.2rem;border-radius:0.5rem;font-weight:600;">
                    <i class="fas fa-table" style="margin-right:0.4rem"></i>Total Records: ${analytics.total_records}
                </div>
                <div class="analytics-stat-chip" style="background:#dcfce7;color:#166534;padding:0.6rem 1.2rem;border-radius:0.5rem;font-weight:600;">
                    <i class="fas fa-hashtag" style="margin-right:0.4rem"></i>Numeric Columns: ${numericFields.length}
                </div>
                <div class="analytics-stat-chip" style="background:#fef9c3;color:#854d0e;padding:0.6rem 1.2rem;border-radius:0.5rem;font-weight:600;">
                    <i class="fas fa-font" style="margin-right:0.4rem"></i>Categorical Columns: ${categoricalFields.length}
                </div>
            </div>
        `;

        // ── Numeric Charts (Bar: Min / Mean / Max per field) ────────────────
        if (numericFields.length > 0) {
            html += `<h4 style="margin-bottom:1rem;color:#374151;font-size:1.05rem;border-bottom:2px solid #e5e7eb;padding-bottom:0.5rem;">
                        <i class="fas fa-chart-bar" style="color:#6366f1;margin-right:0.5rem"></i>Numeric Statistics</h4>`;
            html += '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1.25rem;margin-bottom:1.75rem;">';

            for (const [field, stats] of Object.entries(analytics.numeric_stats)) {
                const safeId = field.replace(/[^a-zA-Z0-9]/g, '_');
                html += `
                    <div style="background:#f9fafb;border:1px solid #e5e7eb;border-radius:0.75rem;padding:1.25rem;">
                        <div style="font-weight:600;color:#374151;margin-bottom:0.75rem;font-size:0.9rem;text-transform:uppercase;letter-spacing:.05em">${this.escapeHtml(field)}</div>
                        <div style="display:flex;justify-content:space-between;font-size:0.78rem;color:#6b7280;margin-bottom:0.6rem;">
                            <span>Min: <strong>${stats.min !== undefined ? Number(stats.min).toFixed(2) : '—'}</strong></span>
                            <span>Avg: <strong>${stats.mean !== undefined ? Number(stats.mean).toFixed(2) : '—'}</strong></span>
                            <span>Max: <strong>${stats.max !== undefined ? Number(stats.max).toFixed(2) : '—'}</strong></span>
                            <span>Sum: <strong>${stats.sum !== undefined ? Number(stats.sum).toFixed(2) : '—'}</strong></span>
                        </div>
                        <div style="position:relative;height:180px;">
                            <canvas id="chart_num_${safeId}"></canvas>
                        </div>
                    </div>
                `;
            }
            html += '</div>';
        }

        // ── Categorical Charts (Doughnut per field) ─────────────────────────
        if (categoricalFields.length > 0) {
            html += `<h4 style="margin-bottom:1rem;color:#374151;font-size:1.05rem;border-bottom:2px solid #e5e7eb;padding-bottom:0.5rem;">
                        <i class="fas fa-chart-pie" style="color:#10b981;margin-right:0.5rem"></i>Categorical Distribution</h4>`;
            html += '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1.25rem;">';

            for (const [field, counts] of Object.entries(analytics.categorical_stats)) {
                const safeId = field.replace(/[^a-zA-Z0-9]/g, '_');
                const entries = Object.entries(counts).slice(0, 10);
                const statsRows = entries.map(([v, c]) =>
                    `<span style="display:flex;justify-content:space-between;padding:0.2rem 0;font-size:0.78rem;"><span style="color:#6b7280">${this.escapeHtml(String(v))}</span><strong>${c}</strong></span>`
                ).join('');
                html += `
                    <div style="background:#f9fafb;border:1px solid #e5e7eb;border-radius:0.75rem;padding:1.25rem;">
                        <div style="font-weight:600;color:#374151;margin-bottom:0.75rem;font-size:0.9rem;text-transform:uppercase;letter-spacing:.05em">${this.escapeHtml(field)}</div>
                        <div style="max-height:120px;overflow-y:auto;margin-bottom:0.75rem;">${statsRows}</div>
                        <div style="position:relative;height:200px;">
                            <canvas id="chart_cat_${safeId}"></canvas>
                        </div>
                    </div>
                `;
            }
            html += '</div>';
        }

        analyticsContent.innerHTML = html;

        // ── Render numeric bar charts ───────────────────────────────────────
        const PALETTE = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#3b82f6', '#8b5cf6', '#ec4899'];

        for (const [field, stats] of Object.entries(analytics.numeric_stats || {})) {
            const safeId = field.replace(/[^a-zA-Z0-9]/g, '_');
            const ctx = document.getElementById(`chart_num_${safeId}`);
            if (!ctx) continue;
            try {
                const chart = new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: ['Min', 'Average', 'Max'],
                        datasets: [{
                            label: field,
                            data: [stats.min || 0, stats.mean || 0, stats.max || 0],
                            backgroundColor: ['#60a5fa', '#34d399', '#f97316'],
                            borderRadius: 6,
                            borderSkipped: false
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false },
                            tooltip: { callbacks: { label: ctx => ` ${Number(ctx.raw).toLocaleString()}` } }
                        },
                        scales: { y: { beginAtZero: false, ticks: { font: { size: 11 } } }, x: { ticks: { font: { size: 11 } } } }
                    }
                });
                this.activeCharts.push(chart);
            } catch (err) { console.warn('Numeric chart error:', field, err); }
        }

        // ── Render categorical doughnut charts ──────────────────────────────
        for (const [field, counts] of Object.entries(analytics.categorical_stats || {})) {
            const safeId = field.replace(/[^a-zA-Z0-9]/g, '_');
            const ctx = document.getElementById(`chart_cat_${safeId}`);
            if (!ctx) continue;
            try {
                const entries = Object.entries(counts).slice(0, 10);
                const labels = entries.map(e => String(e[0]));
                const dataVals = entries.map(e => Number(e[1]));
                const bgColors = labels.map((_, i) => `hsl(${(i * 36 + 210) % 360} 70% 58%)`);

                const chart = new Chart(ctx, {
                    type: 'doughnut',
                    data: { labels, datasets: [{ data: dataVals, backgroundColor: bgColors, borderWidth: 2, borderColor: '#fff', hoverOffset: 6 }] },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { position: 'bottom', labels: { boxWidth: 12, font: { size: 11 }, padding: 8 } },
                            tooltip: { callbacks: { label: ctx => ` ${ctx.label}: ${ctx.raw} (${((ctx.raw / dataVals.reduce((a, b) => a + b, 0)) * 100).toFixed(1)}%)` } }
                        }
                    }
                });
                this.activeCharts.push(chart);
            } catch (err) { console.warn('Categorical chart error:', field, err); }
        }
    }

    destroyCharts() {
        if (!this.activeCharts) return;
        this.activeCharts.forEach(c => {
            try { c.destroy(); } catch (e) { }
        });
        this.activeCharts = [];
    }

    async exportTable(tableName) {
        try {
            const response = await fetch(`${this.apiBase}/table/${tableName}/export`);
            const result = await response.json();

            if (result.error) {
                this.showNotification(result.error, 'error');
                return;
            }

            // Download CSV
            const blob = new Blob([result.csv_data], { type: 'text/csv' });
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${tableName}.csv`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);

            this.showNotification('Table exported successfully!', 'success');
        } catch (error) {
            this.showNotification('Failed to export table', 'error');
            console.error('Error exporting table:', error);
        }
    }

    importData() {
        // Simple file input for CSV import
        const input = document.createElement('input');
        input.type = 'file';
        input.accept = '.csv';
        input.onchange = (e) => this.handleFileImport(e.target.files[0]);
        input.click();
    }

    async handleFileImport(file) {
        if (!file) return;

        const reader = new FileReader();
        reader.onload = (e) => {
            try {
                const csv = e.target.result;
                const lines = csv.split('\n').filter(line => line.trim());

                if (lines.length === 0) {
                    this.showNotification('CSV file is empty', 'error');
                    return;
                }

                // Parse CSV headers (handle quotes and commas properly)
                const headers = this.parseCSVLine(lines[0]);

                if (headers.length === 0) {
                    this.showNotification('No valid headers found in CSV', 'error');
                    return;
                }

                const tableName = file.name.replace('.csv', '').replace(/[^a-zA-Z0-9_]/g, '_');
                const schema = {};

                headers.forEach(header => {
                    if (header && header.trim()) {
                        const cleanHeader = header.trim();
                        schema[cleanHeader] = { type: 'text', required: false };
                    }
                });

                // Show confirmation with more details
                const confirmMessage = `Import CSV as table "${tableName}"?\n\nColumns (${headers.length}): ${headers.join(', ')}\nRows: ${lines.length - 1}`;
                if (confirm(confirmMessage)) {
                    this.createTableFromImport(tableName, schema, lines);
                }
            } catch (error) {
                this.showNotification('Failed to parse CSV file: ' + error.message, 'error');
                console.error('CSV parsing error:', error);
            }
        };
        reader.onerror = () => {
            this.showNotification('Failed to read file', 'error');
        };
        reader.readAsText(file);
    }

    async createTableFromImport(tableName, schema, csvLines) {
        try {
            this.showNotification('Creating table and importing data...', 'success');

            // First create the table
            const createResponse = await fetch(`${this.apiBase}/table/${tableName}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ schema })
            });

            const createResult = await createResponse.json();
            if (createResult.error) {
                this.showNotification('Failed to create table: ' + createResult.error, 'error');
                return;
            }

            // Parse and import CSV data records
            const headers = this.parseCSVLine(csvLines[0]);
            let successCount = 0;
            let errorCount = 0;

            for (let i = 1; i < csvLines.length; i++) {
                try {
                    const values = this.parseCSVLine(csvLines[i]);
                    const record = {};

                    // Map values to headers
                    headers.forEach((header, index) => {
                        if (header && header.trim()) {
                            record[header.trim()] = values[index] || '';
                        }
                    });

                    // Import the record
                    const recordResponse = await fetch(`${this.apiBase}/table/${tableName}/records`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(record)
                    });

                    if (recordResponse.ok) {
                        successCount++;
                    } else {
                        errorCount++;
                    }
                } catch (recordError) {
                    errorCount++;
                    console.warn('Failed to import record:', recordError);
                }
            }

            this.showNotification(`Table "${tableName}" created! Imported ${successCount} records${errorCount > 0 ? `, ${errorCount} failed` : ''}.`, 'success');
            this.loadTables();
        } catch (error) {
            this.showNotification('Failed to import data: ' + error.message, 'error');
            console.error('Import error:', error);
        }
    }

    showModal(modalId) {
        const modal = document.getElementById(modalId);
        modal.classList.add('show');
        document.body.style.overflow = 'hidden';
    }

    hideModal(modalId) {
        const modal = document.getElementById(modalId);
        modal.classList.remove('show');
        document.body.style.overflow = '';
        if (modalId === 'analyticsModal') {
            this.destroyCharts();
        }
    }

    showNotification(message, type = 'success') {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;

        document.body.appendChild(notification);

        setTimeout(() => notification.classList.add('show'), 100);
        setTimeout(() => {
            if (notification.parentNode) {
                notification.classList.remove('show');
                setTimeout(() => {
                    if (notification.parentNode) {
                        document.body.removeChild(notification);
                    }
                }, 300);
            }
        }, 3000);
    }

    parseCSVLine(line) {
        const result = [];
        let current = '';
        let inQuotes = false;

        for (let i = 0; i < line.length; i++) {
            const char = line[i];
            const nextChar = line[i + 1];

            if (char === '"') {
                if (inQuotes && nextChar === '"') {
                    // Escaped quote
                    current += '"';
                    i++; // Skip next quote
                } else {
                    // Toggle quote state
                    inQuotes = !inQuotes;
                }
            } else if (char === ',' && !inQuotes) {
                // End of field
                result.push(current.trim());
                current = '';
            } else {
                current += char;
            }
        }

        // Add last field
        result.push(current.trim());
        return result;
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    capitalize(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.dataManager = new DataManager();
});
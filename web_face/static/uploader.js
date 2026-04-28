function dashboardApp() {
    return {
        stages: [
            { key: 'upload', label: '1. Загрузка', status: 'pending', message: '' },
            { key: 'cleaning', label: '2. Очистка', status: 'pending', message: '' },
            { key: 'ai', label: '3. Анализ AI', status: 'pending', message: '' },
            { key: 'chart', label: '4. Построение', status: 'pending', message: '' },
            { key: 'report', label: '5. Отчёт', status: 'pending', message: '' },
            { key: 'view', label: '6. Просмотр', status: 'pending', message: '' },
        ],
        charts: [],
        anomalies: [],
        forecasts: [],
        sessionId: '',
        jobId: '',
        accessToken: '',
        userId: 'demo-analyst',
        userRole: 'analyst',
        chatMessages: [],
        chatQuestion: '',
        downloadUrl: '',
        errorMessage: '',
        async initAuth() {
            if (this.accessToken) {
                return;
            }
            const response = await fetch('/api/auth/demo-login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ user_id: this.userId, role: this.userRole }),
            });
            const payload = await response.json();
            this.accessToken = payload.access_token;
        },
        authHeaders() {
            return { Authorization: `Bearer ${this.accessToken}` };
        },
        async handleDrop(event) {
            const file = event.dataTransfer.files[0];
            if (file) {
                await this.uploadFile(file);
            }
        },
        async handleSelect(event) {
            const file = event.target.files[0];
            if (file) {
                await this.uploadFile(file);
            }
        },
        async uploadFile(file) {
            await this.initAuth();
            this.errorMessage = '';
            this.charts = [];
            this.anomalies = [];
            this.forecasts = [];
            this.sessionId = '';
            this.jobId = '';
            this.chatMessages = [];
            renderChartGallery([]);
            renderChatChart(null);
            const formData = new FormData();
            formData.append('file', file);
            try {
                const response = await fetch('/api/upload', { method: 'POST', headers: this.authHeaders(), body: formData });
                const payload = await response.json();
                if (!response.ok) {
                    throw new Error(payload.detail || 'Ошибка постановки файла в очередь');
                }
                this.jobId = payload.job_id;
                await this.pollJobStatus();
            } catch (error) {
                this.errorMessage = error.message;
            }
        },
        async pollJobStatus() {
            if (!this.jobId) {
                return;
            }
            const startedAt = Date.now();
            while (Date.now() - startedAt < 180000) {
                const response = await fetch(`/api/job/${this.jobId}`, { headers: this.authHeaders() });
                const payload = await response.json();
                if (!response.ok) {
                    throw new Error(payload.detail || 'Не удалось получить статус job');
                }
                if (payload.status === 'completed' && payload.session_id) {
                    this.sessionId = payload.session_id;
                    this.downloadUrl = `/api/download/${payload.session_id}`;
                    await this.loadSessionCatalog();
                    return;
                }
                if (payload.status === 'failed') {
                    throw new Error(payload.detail || 'Job завершился с ошибкой');
                }
                await new Promise((resolve) => setTimeout(resolve, 2000));
            }
            throw new Error('Истекло время ожидания завершения job');
        },
        async loadSessionCatalog() {
            const response = await fetch(`/api/admin/session/${this.sessionId}`, { headers: { ...this.authHeaders(), 'X-Admin-API-Key': '' } });
            const payload = await response.json();
            if (payload.session) {
                this.stages = payload.session.stages;
                this.charts = payload.session.charts || [];
                this.anomalies = payload.session.anomalies || [];
                this.forecasts = payload.session.forecasts || [];
                renderChartGallery(this.charts);
            }
        },
        async sendChatQuestion() {
            await this.initAuth();
            if (!this.sessionId || !this.chatQuestion.trim()) {
                return;
            }
            const question = this.chatQuestion.trim();
            this.chatQuestion = '';
            try {
                const response = await fetch(`/api/chat/${this.sessionId}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json', ...this.authHeaders() },
                    body: JSON.stringify({ question, history: this.chatMessages }),
                });
                const payload = await response.json();
                if (!response.ok) {
                    throw new Error(payload.detail || 'Ошибка чата');
                }
                this.chatMessages = payload.history;
                renderChatChart(payload.chart_payload || null);
            } catch (error) {
                this.errorMessage = error.message;
            }
        },
    }
}

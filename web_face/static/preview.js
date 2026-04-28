function renderChartGallery(charts) {
    const container = document.getElementById('charts-gallery');
    if (!container) {
        return;
    }
    container.innerHTML = '';
    charts.forEach((chart) => {
        const card = document.createElement('article');
        card.className = 'bg-white rounded-2xl shadow-sm border border-slate-200 p-4';
        card.innerHTML = `
            <h3 class="text-lg font-semibold mb-3">${chart.blueprint.title}</h3>
            <div>${chart.html_snippet}</div>
            <p class="mt-3 text-sm text-slate-600">${chart.blueprint.insight}</p>
        `;
        container.appendChild(card);
    });
}

function renderChatChart(chartPayload) {
    const container = document.getElementById('chat-chart');
    if (!container) {
        return;
    }
    container.innerHTML = '';
    if (!chartPayload) {
        return;
    }

    const card = document.createElement('article');
    card.className = 'bg-slate-50 border border-slate-200 rounded-xl p-4';

    if (chartPayload.chart_type === 'bar') {
        const bars = chartPayload.x.map((label, index) => `
            <div class="mb-2">
                <div class="text-xs text-slate-500">${label}</div>
                <div class="h-3 bg-blue-600 rounded" style="width: ${Math.max(8, chartPayload.y[index] * 10)}px"></div>
            </div>
        `).join('');
        card.innerHTML = `<h3 class="font-semibold mb-3">${chartPayload.title}</h3>${bars}`;
    } else {
        const points = chartPayload.y.map((value, index) => `${chartPayload.x[index]}: ${value}`).join(' • ');
        card.innerHTML = `<h3 class="font-semibold mb-3">${chartPayload.title}</h3><p class="text-sm text-slate-700">${points}</p>`;
    }

    container.appendChild(card);
}

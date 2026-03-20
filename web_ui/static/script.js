let isRunning = false;
let pollingInterval = null;

// V5 - Login Toggle Logic
document.getElementById('has_login')?.addEventListener('change', function() {
    const fields = document.getElementById('login_fields');
    if (this.checked) {
        fields.classList.remove('hidden');
    } else {
        fields.classList.add('hidden');
    }
});

async function startAutomation() {
    const websiteUrl = document.getElementById('website_url').value;
    const fileInput = document.getElementById('file');
    
    if (!websiteUrl || (!websiteUrl.startsWith('http://') && !websiteUrl.startsWith('https://'))) {
        alert("Please enter a valid Website URL (must start with http:// or https://)");
        return;
    }

    if (!fileInput.files.length) {
        alert("Please select an Excel file first.");
        return;
    }

    const hasLogin = document.getElementById('has_login').checked;
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    if (hasLogin && (!username || !password)) {
        alert("Username and Password are required for login-enabled sites.");
        return;
    }

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    formData.append('website_url', websiteUrl);
    formData.append('has_login', hasLogin);
    formData.append('username', username);
    formData.append('password', password);
    formData.append('dry_run', document.getElementById('dry_run').checked);
    formData.append('headless', document.getElementById('headless').checked);

    try {
        const res = await fetch('/run', { method: 'POST', body: formData });
        const data = await res.json();
        
        if (data.error) {
            alert(data.error);
        } else {
            // Reset UI states for new run
            document.getElementById('activity-timeline').innerHTML = '';
            document.getElementById('activity-timeline').dataset.count = "0";
            document.getElementById('records-body').innerHTML = '';
            document.getElementById('records-body').dataset.lastJson = "";
            
            showNotification("🚀 Automation Started", "success");
            startPolling();
        }

    } catch (e) {
        alert("Execution failed: " + e);
    }
}

function startPolling() {
    if (pollingInterval) return;
    updateUI(); // Immediate first call
    pollingInterval = setInterval(updateUI, 1200);
}

async function updateUI() {
    try {
        const summaryRes = await fetch('/summary');
        const state = await summaryRes.json();

        // Update Stats
        document.getElementById('total-count').innerText = state.total;
        document.getElementById('success-count').innerText = state.success;
        document.getElementById('failed-count').innerText = state.failed;
        document.getElementById('skipped-count').innerText = state.skipped;

        // Progress Bar
        const progress = state.total > 0 ? (state.processed / state.total) * 100 : 0;
        document.getElementById('progress-bar').style.width = `${progress}%`;
        document.getElementById('progress-text').innerText = `${Math.round(progress)}%`;

        // V5 Current Step
        document.getElementById('current-step').innerText = state.current_step;

        // Status Indicator
        const statusDot = document.getElementById('status-dot');
        const statusText = document.getElementById('status-text');
        statusDot.className = `status-dot status-${state.status}`;
        statusText.innerText = state.status.charAt(0).toUpperCase() + state.status.slice(1);

        // V5 Activity Timeline (Zero-Flicker Incremental Update)
        const timeline = document.getElementById('activity-timeline');
        const currentCount = state.activity_timeline.length;
        const lastCount = parseInt(timeline.dataset.count || "0");

        if (currentCount > lastCount) {
            // Only add new items
            const newItems = state.activity_timeline.slice(lastCount);
            newItems.forEach(msg => {
                const li = document.createElement('li');
                li.className = "relative pl-8 animate-in fade-in slide-in-from-left-2 transition-all mb-4";
                li.innerHTML = `
                   <span class="absolute left-0 top-1 w-6 h-6 bg-slate-800 rounded-full border border-white/10 flex items-center justify-center z-10 text-[10px]">
                     ${msg.includes('✔') || msg.includes('✅') ? '✔' : (msg.includes('❌') ? '❌' : '⚡')}
                   </span>
                   <p class="text-[11px] text-slate-300 leading-relaxed font-semibold">${msg}</p>
                `;
                timeline.prepend(li); // Newest at top
            });
            timeline.dataset.count = currentCount;
        }

        // Records Table (Update only on change)
        const tableBody = document.getElementById('records-body');
        const recordsJSON = JSON.stringify(state.records);
        if (tableBody.dataset.lastJson !== recordsJSON) {
            tableBody.innerHTML = state.records.map(rec => `
                <tr class="border-b border-white/5 transition-colors hover:bg-white/[0.02]">
                    <td class="py-4 px-6 text-sm font-bold text-slate-200">${rec.id}</td>
                    <td class="py-4 px-6">
                        <span class="px-3 py-1 rounded-full text-[10px] font-black uppercase ${getStatusClass(rec.status)}">
                            ${rec.status}
                        </span>
                    </td>
                    <td class="py-4 px-6 text-[11px] text-slate-400 italic">
                        ${rec.msg}
                    </td>
                </tr>
            `).reverse().join('');
            tableBody.dataset.lastJson = recordsJSON;
        }


        // Failed Download Button Visibility
        document.getElementById('download-btn').style.display = state.failed > 0 ? 'flex' : 'none';

        if (state.status !== 'running' && isRunning) {
            showNotification("🏁 Automation Finished", "info");
        }

        if (state.status === 'error' && !document.getElementById('error-modal').classList.contains('flex')) {
            showError(state.activity_timeline[state.activity_timeline.length - 1] || "An unexpected error occurred.");
        }

        isRunning = state.status === 'running';

    } catch (e) {
        console.error("Polling error:", e);
    }
}

function showError(msg) {
    const modal = document.getElementById('error-modal');
    document.getElementById('error-message').innerText = msg.replace('❌ Error: ', '');
    modal.classList.remove('hidden');
    modal.classList.add('flex');
}

function closeError() {
    const modal = document.getElementById('error-modal');
    modal.classList.add('hidden');
    modal.classList.remove('flex');
}


function getStatusClass(status) {
    if (status === 'Success') return 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20';
    if (status === 'Failed' || status === 'Critical Error') return 'bg-rose-500/10 text-rose-400 border border-rose-500/20';
    if (status === 'Skipped') return 'bg-amber-500/10 text-amber-400 border border-amber-500/20';
    return 'bg-slate-500/10 text-slate-400 border border-white/10';
}


function showNotification(msg, type) {
    const toast = document.createElement('div');
    toast.className = `fixed bottom-10 right-10 px-8 py-4 rounded-3xl glass border shadow-2xl z-50 transform translate-y-32 transition-all duration-500 ${type === 'success' ? 'border-emerald-500/30' : 'border-sky-500/30'}`;
    toast.innerHTML = `<span class="font-black text-xs uppercase tracking-widest">${msg}</span>`;
    document.body.appendChild(toast);
    
    setTimeout(() => { toast.classList.remove('translate-y-32'); }, 100);
    setTimeout(() => { 
        toast.classList.add('translate-y-32');
        setTimeout(() => toast.remove(), 500);
    }, 5000);
}

function downloadFailed() {
    window.location.href = "/download-failed";
}

// Global start
document.addEventListener('DOMContentLoaded', () => {
    startPolling();
});

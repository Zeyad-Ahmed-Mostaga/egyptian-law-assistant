// ═══════════════════════════════════════════════════════════════
// Egyptian Smart Legal Advisor — Frontend Application
// Pure JavaScript — No frameworks
// ═══════════════════════════════════════════════════════════════

// ═══════════════════════════════════
// 1. CONFIG & STATE
// ═══════════════════════════════════
const API_BASE = 'http://localhost:8000';
let isLoading = false;
let chatHistory = [];
let systemReady = false;

// DOM Elements
const loadingOverlay = document.getElementById('loadingOverlay');
const loadingStatus = document.getElementById('loadingStatus');
const statusBadge = document.getElementById('statusBadge');
const sourcesList = document.getElementById('sourcesList');
const dbStatus = document.getElementById('dbStatus');
const totalChunks = document.getElementById('totalChunks');
const embedModel = document.getElementById('embedModel');
const rerankModel = document.getElementById('rerankModel');
const llmModel = document.getElementById('llmModel');
const welcomeScreen = document.getElementById('welcomeScreen');
const chatContainer = document.getElementById('chatContainer');
const questionInput = document.getElementById('questionInput');
const sendBtn = document.getElementById('sendBtn');
const charCount = document.getElementById('charCount');
const clearChatBtn = document.getElementById('clearChatBtn');
const menuToggle = document.getElementById('menuToggle');
const sidebar = document.getElementById('sidebar');

// ═══════════════════════════════════
// 2. STARTUP — CHECK SYSTEM STATUS
// ═══════════════════════════════════
async function checkSystemStatus() {
    try {
        const response = await fetch(`${API_BASE}/api/status`);
        const status = await response.json();

        if (status.ready) {
            systemReady = true;
            hideLoadingOverlay();
            updateSidebarStatus(status);
            await loadSources();
        } else {
            loadingStatus.textContent = 'جاري تحميل النظام...';
            setTimeout(checkSystemStatus, 2000);
        }
    } catch (error) {
        console.error('Error checking status:', error);
        loadingStatus.textContent = 'خطأ في الاتصال بالخادم. إعادة المحاولة...';
        setTimeout(checkSystemStatus, 3000);
    }
}

function hideLoadingOverlay() {
    loadingOverlay.classList.add('fade-out');
    setTimeout(() => {
        loadingOverlay.classList.add('hidden');
    }, 500);
}

function updateSidebarStatus(status) {
    // Update status badge
    statusBadge.className = 'status-badge ready';
    statusBadge.innerHTML = `
        <span class="status-dot"></span>
        <span class="status-text">جاهز</span>
    `;

    // Update DB info
    dbStatus.textContent = status.vectordb_status === 'loaded_from_disk' 
        ? 'محمّل من القرص' 
        : 'تم إنشاؤه حديثاً';
    totalChunks.textContent = status.total_chunks.toLocaleString('ar-EG');

    // Update models info
    embedModel.textContent = status.embed_model;
    rerankModel.textContent = status.rerank_model;
    llmModel.textContent = status.llm_model;
}

async function loadSources() {
    try {
        const response = await fetch(`${API_BASE}/api/sources`);
        const sources = await response.json();

        sourcesList.innerHTML = sources.map(source => `
            <div class="source-item ${source.loaded ? 'loaded' : ''}">
                <span class="source-icon">📄</span>
                <span class="source-name">${source.name}</span>
                ${source.loaded ? '<span class="source-check">✓</span>' : ''}
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading sources:', error);
    }
}

// ═══════════════════════════════════
// 3. CHAT — SEND MESSAGE
// ═══════════════════════════════════
async function sendMessage(question) {
    if (!question.trim() || isLoading || !systemReady) return;

    isLoading = true;
    sendBtn.disabled = true;
    questionInput.disabled = true;

    // Hide welcome screen
    if (welcomeScreen && !welcomeScreen.classList.contains('hidden')) {
        welcomeScreen.classList.add('hidden');
    }

    // Add user message
    addUserMessage(question);
    chatHistory.push({ role: 'user', content: question });

    // Clear input
    questionInput.value = '';
    updateCharCount();
    autoResizeTextarea();

    // Add typing indicator
    const typingIndicator = createTypingIndicator();
    chatContainer.appendChild(typingIndicator);
    scrollToBottom();

    try {
        // Create assistant message bubble
        const assistantMessage = createAssistantMessage();
        chatContainer.removeChild(typingIndicator);
        chatContainer.appendChild(assistantMessage.container);
        scrollToBottom();

        // Stream response
        await streamResponse(question, assistantMessage);

    } catch (error) {
        console.error('Error sending message:', error);
        chatContainer.removeChild(typingIndicator);
        addErrorMessage('حدث خطأ أثناء معالجة السؤال. يرجى المحاولة مرة أخرى.');
    } finally {
        isLoading = false;
        sendBtn.disabled = false;
        questionInput.disabled = false;
        questionInput.focus();
    }
}

async function streamResponse(question, assistantMessage) {
    const response = await fetch(`${API_BASE}/api/ask`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question }),
    });

    if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    let fullAnswer = '';
    let sources = [];
    let processingTime = 0;

    while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop(); // Keep incomplete line in buffer

        for (const line of lines) {
            if (line.startsWith('data: ')) {
                const data = line.slice(6);

                if (data === '[DONE]') {
                    // Remove streaming cursor
                    assistantMessage.removeCursor();
                    // Add sources if available
                    if (sources.length > 0) {
                        assistantMessage.addSources(sources);
                    }
                    // Save to history
                    chatHistory.push({ role: 'assistant', content: fullAnswer, sources });
                    continue;
                }

                if (data.startsWith('[SOURCES]:')) {
                    const sourcesJson = data.slice(10);
                    sources = JSON.parse(sourcesJson);
                    continue;
                }

                if (data.startsWith('[TIME]:')) {
                    processingTime = parseFloat(data.slice(7));
                    continue;
                }

                if (data.startsWith('[ERROR]:')) {
                    const errorJson = data.slice(8);
                    const errorData = JSON.parse(errorJson);
                    throw new Error(errorData.error);
                }

                // Regular token
                const token = data.replace(/\\n/g, '\n');
                fullAnswer += token;
                assistantMessage.appendToken(token);
                scrollToBottom();
            }
        }
    }
}

// ═══════════════════════════════════
// 4. DOM HELPERS — BUBBLE BUILDERS
// ═══════════════════════════════════
function addUserMessage(text) {
    const message = document.createElement('div');
    message.className = 'message user';
    message.innerHTML = `
        <div class="message-avatar">👤</div>
        <div class="message-content">
            <div class="message-header">
                <span class="message-sender">أنت</span>
                <span class="message-time">${formatTimestamp()}</span>
            </div>
            <div class="message-bubble">${escapeHtml(text)}</div>
        </div>
    `;
    chatContainer.appendChild(message);
    scrollToBottom();
}

function createAssistantMessage() {
    const container = document.createElement('div');
    container.className = 'message assistant';

    const timestamp = formatTimestamp();
    
    container.innerHTML = `
        <div class="message-avatar">🏛️</div>
        <div class="message-content">
            <div class="message-header">
                <span class="message-sender">المستشار القانوني</span>
                <span class="message-time">${timestamp}</span>
            </div>
            <div class="message-bubble">
                <span class="message-text"></span><span class="streaming-cursor">|</span>
            </div>
        </div>
    `;

    const textElement = container.querySelector('.message-text');
    const cursorElement = container.querySelector('.streaming-cursor');
    const contentElement = container.querySelector('.message-content');

    return {
        container,
        appendToken: (token) => {
            textElement.textContent += token;
        },
        removeCursor: () => {
            if (cursorElement) {
                cursorElement.remove();
            }
        },
        addSources: (sources) => {
            const sourcesSection = createSourcesSection(sources);
            contentElement.appendChild(sourcesSection);
        }
    };
}

function createTypingIndicator() {
    const indicator = document.createElement('div');
    indicator.className = 'message assistant';
    indicator.innerHTML = `
        <div class="message-avatar">🏛️</div>
        <div class="message-content">
            <div class="message-header">
                <span class="message-sender">المستشار القانوني</span>
                <span class="message-time">${formatTimestamp()}</span>
            </div>
            <div class="message-bubble">
                <div class="typing-indicator">
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                </div>
            </div>
        </div>
    `;
    return indicator;
}

function createSourcesSection(sources) {
    const section = document.createElement('div');
    section.className = 'sources-section';

    const toggleBtn = document.createElement('button');
    toggleBtn.className = 'sources-toggle';
    toggleBtn.innerHTML = `
        <span class="sources-toggle-icon">◀</span>
        <span>📚 المصادر القانونية المستخدمة (${sources.length})</span>
    `;

    const content = document.createElement('div');
    content.className = 'sources-content';
    content.innerHTML = sources.map((source, index) => `
        <div class="source-card">
            <div class="source-card-header">
                <span class="source-card-name">${source.source}</span>
                <span class="source-card-index">جزء #${source.chunk_index}</span>
            </div>
            <div class="source-card-preview">${escapeHtml(source.preview)}</div>
        </div>
    `).join('');

    toggleBtn.addEventListener('click', () => {
        toggleBtn.classList.toggle('expanded');
        content.classList.toggle('expanded');
    });

    section.appendChild(toggleBtn);
    section.appendChild(content);
    return section;
}

function addErrorMessage(errorText) {
    const message = document.createElement('div');
    message.className = 'message assistant';
    message.innerHTML = `
        <div class="message-avatar">⚠️</div>
        <div class="message-content">
            <div class="message-header">
                <span class="message-sender">خطأ</span>
                <span class="message-time">${formatTimestamp()}</span>
            </div>
            <div class="message-bubble error-message">
                ${escapeHtml(errorText)}
                <button class="retry-btn" onclick="retryLastQuestion()">إعادة المحاولة</button>
            </div>
        </div>
    `;
    chatContainer.appendChild(message);
    scrollToBottom();
}

function formatTimestamp() {
    const now = new Date();
    return now.toLocaleTimeString('ar-EG', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ═══════════════════════════════════
// 5. UI INTERACTIONS
// ═══════════════════════════════════
function autoResizeTextarea() {
    questionInput.style.height = 'auto';
    questionInput.style.height = Math.min(questionInput.scrollHeight, 120) + 'px';
}

function updateCharCount() {
    const count = questionInput.value.length;
    charCount.textContent = count.toLocaleString('ar-EG');
    sendBtn.disabled = count === 0 || isLoading || !systemReady;
}

function scrollToBottom() {
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function clearChat() {
    if (!confirm('هل أنت متأكد من مسح المحادثة؟')) return;
    
    chatHistory = [];
    chatContainer.innerHTML = '';
    welcomeScreen.classList.remove('hidden');
    chatContainer.appendChild(welcomeScreen);
}

function retryLastQuestion() {
    const lastUserMessage = chatHistory.filter(msg => msg.role === 'user').pop();
    if (lastUserMessage) {
        sendMessage(lastUserMessage.content);
    }
}

function toggleSidebar() {
    sidebar.classList.toggle('open');
}

// ═══════════════════════════════════
// 6. EVENT LISTENERS
// ═══════════════════════════════════
// Send button
sendBtn.addEventListener('click', () => {
    sendMessage(questionInput.value);
});

// Input events
questionInput.addEventListener('input', () => {
    updateCharCount();
    autoResizeTextarea();
});

questionInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage(questionInput.value);
    }
});

// Clear chat button
clearChatBtn.addEventListener('click', clearChat);

// Menu toggle (mobile)
menuToggle.addEventListener('click', toggleSidebar);

// Example questions
document.querySelectorAll('.example-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const question = btn.dataset.question;
        questionInput.value = question;
        updateCharCount();
        autoResizeTextarea();
        sendMessage(question);
        
        // Close sidebar on mobile
        if (window.innerWidth <= 768) {
            sidebar.classList.remove('open');
        }
    });
});

// Close sidebar when clicking outside (mobile)
document.addEventListener('click', (e) => {
    if (window.innerWidth <= 768 && 
        sidebar.classList.contains('open') &&
        !sidebar.contains(e.target) &&
        !menuToggle.contains(e.target)) {
        sidebar.classList.remove('open');
    }
});

// ═══════════════════════════════════
// 7. INITIALIZATION
// ═══════════════════════════════════
document.addEventListener('DOMContentLoaded', () => {
    console.log('🏛️ Egyptian Smart Legal Advisor — Starting...');
    checkSystemStatus();
});

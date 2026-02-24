// EYWA Web UI JavaScript

// State management
let currentVideoData = null;

// DOM Elements
const summarizeForm = document.getElementById('summarizeForm');
const questionForm = document.getElementById('questionForm');
const loadingState = document.getElementById('loadingState');
const errorState = document.getElementById('errorState');
const resultsSection = document.getElementById('resultsSection');
const summaryContent = document.getElementById('summaryContent');
const answerDisplay = document.getElementById('answerDisplay');
const answerContent = document.getElementById('answerContent');
const questionsList = document.getElementById('questionsList');
const summarizeBtn = document.getElementById('summarizeBtn');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
});

function setupEventListeners() {
    // Summarize form submission
    if (summarizeForm) {
        summarizeForm.addEventListener('submit', handleSummarize);
    }

    // Question form submission
    if (questionForm) {
        questionForm.addEventListener('submit', handleQuestion);
    }
}

// Handle video summarization
async function handleSummarize(e) {
    e.preventDefault();

    const formData = new FormData(summarizeForm);
    const url = formData.get('url');
    const language = formData.get('language');

    // Show loading state
    hideAllStates();
    loadingState.style.display = 'block';
    setButtonLoading(summarizeBtn, true);

    try {
        const response = await fetch('/api/summarize', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Failed to summarize video');
        }

        // Store video data
        currentVideoData = {
            videoId: data.video_id,
            url: url,
            language: language
        };

        // Display results
        displaySummary(data);
        displaySuggestedQuestions(data.suggested_questions || []);

        // Populate hidden fields in question form
        document.getElementById('currentVideoId').value = data.video_id;
        document.getElementById('currentVideoUrl').value = url;
        document.getElementById('currentLanguage').value = language;

        // Show results
        hideAllStates();
        resultsSection.style.display = 'block';
        
        // Scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

    } catch (error) {
        console.error('Error:', error);
        showError(error.message);
    } finally {
        setButtonLoading(summarizeBtn, false);
    }
}

// Handle question asking
async function handleQuestion(e) {
    e.preventDefault();

    const formData = new FormData(questionForm);
    const question = formData.get('question');

    if (!question.trim()) {
        return;
    }

    // Show loading in answer area
    answerDisplay.style.display = 'block';
    answerContent.innerHTML = '<div class="loader" style="width: 30px; height: 30px;"></div> <p>Thinking...</p>';

    try {
        const response = await fetch('/api/ask', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Failed to get answer');
        }

        // Display answer
        displayAnswer(data);

        // Clear question input
        document.getElementById('questionInput').value = '';

    } catch (error) {
        console.error('Error:', error);
        answerContent.innerHTML = `<p style="color: var(--error-color);">❌ Error: ${error.message}</p>`;
    }
}

// Display summary
function displaySummary(data) {
    let html = '';

    // Title
    if (data.title) {
        html += `<h3 style="color: var(--primary-color); margin-bottom: 1.5rem;">🎥 ${data.title}</h3>`;
    }

    // Key Points
    if (data.key_points && data.key_points.length > 0) {
        html += `<h4 style="margin-top: 1.5rem; margin-bottom: 1rem;">📌 Key Points:</h4>`;
        html += '<ol style="margin-left: 1.5rem;">';
        data.key_points.forEach(point => {
            html += `<li style="margin-bottom: 0.75rem;">${escapeHtml(point)}</li>`;
        });
        html += '</ol>';
    }

    // Core Takeaway
    if (data.core_takeaway) {
        html += `<h4 style="margin-top: 1.5rem; margin-bottom: 1rem;">🧠 Core Takeaway:</h4>`;
        html += `<p style="background: var(--background); padding: 1rem; border-radius: var(--radius-md); border-left: 4px solid var(--primary-color);">${escapeHtml(data.core_takeaway)}</p>`;
    }

    summaryContent.innerHTML = html;
}

// Display suggested questions
function displaySuggestedQuestions(questions) {
    if (!questions || questions.length === 0) {
        questionsList.innerHTML = '';
        return;
    }

    let html = '';
    questions.forEach(question => {
        html += `<span class="question-badge" onclick="askSuggestedQuestion('${escapeHtml(question, true)}')">${escapeHtml(question)}</span>`;
    });

    questionsList.innerHTML = html;
}

// Ask a suggested question
function askSuggestedQuestion(question) {
    document.getElementById('questionInput').value = question;
    questionForm.dispatchEvent(new Event('submit'));
}

// Display answer
function displayAnswer(data) {
    let html = '';

    if (data.is_found) {
        html += `<div style="margin-bottom: 1rem;">`;
        html += `<strong style="color: var(--primary-color);">❓ Question:</strong> ${escapeHtml(document.getElementById('questionInput').value)}`;
        html += `</div>`;
        html += `<div>`;
        html += `<strong style="color: var(--success-color);">💡 Answer:</strong>`;
        html += `<p style="margin-top: 0.5rem;">${escapeHtml(data.answer)}</p>`;
        html += `</div>`;
    } else {
        html += `<p style="color: var(--warning-color);">${escapeHtml(data.answer)}</p>`;
    }

    answerContent.innerHTML = html;
    answerDisplay.style.display = 'block';
}

// Show error state
function showError(message) {
    hideAllStates();
    errorState.style.display = 'block';
    document.getElementById('errorMessage').textContent = message;
}

// Hide all state elements
function hideAllStates() {
    loadingState.style.display = 'none';
    errorState.style.display = 'none';
    resultsSection.style.display = 'none';
}

// Set button loading state
function setButtonLoading(button, isLoading) {
    if (!button) return;

    const btnText = button.querySelector('.btn-text');
    const btnLoader = button.querySelector('.btn-loader');

    if (isLoading) {
        button.disabled = true;
        if (btnText) btnText.style.display = 'none';
        if (btnLoader) btnLoader.style.display = 'inline';
    } else {
        button.disabled = false;
        if (btnText) btnText.style.display = 'inline';
        if (btnLoader) btnLoader.style.display = 'none';
    }
}

// Escape HTML to prevent XSS
function escapeHtml(text, forAttribute = false) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };

    const escaped = text.replace(/[&<>"']/g, m => map[m]);
    
    if (forAttribute) {
        return escaped.replace(/"/g, '&quot;');
    }
    
    return escaped;
}

// Utility: Show notification (optional enhancement)
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'error' ? 'var(--error-color)' : 'var(--success-color)'};
        color: white;
        border-radius: var(--radius-md);
        box-shadow: var(--shadow-lg);
        z-index: 1000;
        animation: slideInRight 0.3s ease-out;
    `;

    document.body.appendChild(notification);

    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease-out';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add animation styles
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }

    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

/**
 * WeNews AI — Frontend Application Logic
 *
 * Handles view navigation, session management, chat submission,
 * rich markdown rendering, and UI micro-interactions.
 */

// ═══════════════════════════════════════════════════════════════
// Session Management
// ═══════════════════════════════════════════════════════════════

const SESSION_ID = crypto.randomUUID
    ? crypto.randomUUID()
    : 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
          const r = (Math.random() * 16) | 0;
          return (c === 'x' ? r : (r & 0x3) | 0x8).toString(16);
      });

// ═══════════════════════════════════════════════════════════════
// View Navigation
// ═══════════════════════════════════════════════════════════════

function navigateTo(pageId) {
    const current = document.querySelector('.view.active');
    if (current) {
        current.classList.remove('active');
    }

    // Allow CSS transition to flush
    requestAnimationFrame(() => {
        requestAnimationFrame(() => {
            const target = document.getElementById(pageId);
            if (target) {
                target.classList.add('active');

                // Focus input when entering chat
                if (pageId === 'chat-page') {
                    const input = document.getElementById('user-input');
                    if (input) setTimeout(() => input.focus(), 400);
                }
            }
        });
    });
}

// ═══════════════════════════════════════════════════════════════
// Markdown Renderer
// ═══════════════════════════════════════════════════════════════

/**
 * Convert markdown text from the agent into safe, styled HTML.
 * Supports: headers, bold, italic, links, lists, tables, code, hr.
 */
function renderMarkdown(raw) {
    // 1. Escape HTML entities
    let html = raw
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');

    // 2. Code blocks (``` ... ```)
    html = html.replace(/```(\w*)\n?([\s\S]*?)```/g, (_, lang, code) => {
        return `<pre><code>${code.trim()}</code></pre>`;
    });

    // 3. Inline code (`...`)
    html = html.replace(/`([^`]+)`/g, '<code>$1</code>');

    // 4. Tables (| ... | ... |)
    html = html.replace(
        /((?:^\|.+\|$\n?)+)/gm,
        (tableBlock) => {
            const rows = tableBlock.trim().split('\n');
            if (rows.length < 2) return tableBlock;

            let tableHtml = '<table>';
            rows.forEach((row, i) => {
                // Skip separator row (|---|---|)
                if (/^\|[\s\-:|]+\|$/.test(row)) return;

                const cells = row
                    .split('|')
                    .filter(c => c.trim() !== '');

                const tag = i === 0 ? 'th' : 'td';
                const rowTag = i === 0 ? 'thead' : '';
                const rowTagClose = i === 0 ? '</thead><tbody>' : '';

                tableHtml += '<tr>';
                cells.forEach(cell => {
                    tableHtml += `<${tag}>${cell.trim()}</${tag}>`;
                });
                tableHtml += '</tr>';
                if (i === 0) tableHtml += '</thead><tbody>';
            });
            tableHtml += '</tbody></table>';
            return tableHtml;
        }
    );

    // 5. Headers (## ... and ### ...)
    html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>');
    html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>');

    // 6. Horizontal rules
    html = html.replace(/^---+$/gm, '<hr>');

    // 7. Bold (**text**)
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

    // 8. Italic (*text*)
    html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');

    // 9. Links [text](url)
    html = html.replace(
        /\[([^\]]+)\]\((https?:\/\/[^\)]+)\)/g,
        '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>'
    );

    // 10. Unordered list items (- text or • text)
    html = html.replace(/^[\-•]\s+(.+)$/gm, '<li>$1</li>');
    html = html.replace(/((?:<li>.*<\/li>\n?)+)/g, '<ul>$1</ul>');

    // 11. Numbered list items (1. text)
    html = html.replace(/^\d+\.\s+(.+)$/gm, '<li>$1</li>');

    // 12. Line breaks (but not inside block elements)
    html = html.replace(/\n/g, '<br>');

    // Clean up excess <br> around block elements
    html = html.replace(/<br>\s*(<h[23]>)/g, '$1');
    html = html.replace(/(<\/h[23]>)\s*<br>/g, '$1');
    html = html.replace(/<br>\s*(<table>)/g, '$1');
    html = html.replace(/(<\/table>)\s*<br>/g, '$1');
    html = html.replace(/<br>\s*(<ul>)/g, '$1');
    html = html.replace(/(<\/ul>)\s*<br>/g, '$1');
    html = html.replace(/<br>\s*(<pre>)/g, '$1');
    html = html.replace(/(<\/pre>)\s*<br>/g, '$1');
    html = html.replace(/<br>\s*<hr>/g, '<hr>');
    html = html.replace(/<hr>\s*<br>/g, '<hr>');

    return html;
}

// ═══════════════════════════════════════════════════════════════
// Chat UI Helpers
// ═══════════════════════════════════════════════════════════════

function getTimestamp() {
    return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

/**
 * Append a message bubble to the chat body.
 */
function appendMessage(content, className, useMarkdown = false) {
    const chatBody = document.getElementById('chat-body');
    const div = document.createElement('div');
    div.className = `message ${className}`;

    if (useMarkdown) {
        div.innerHTML = renderMarkdown(content);
    } else {
        div.textContent = content;
    }

    // Timestamp
    const timeSpan = document.createElement('div');
    timeSpan.className = 'msg-time';
    timeSpan.textContent = getTimestamp();
    div.appendChild(timeSpan);

    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight;
    return div;
}

/**
 * Show the animated typing indicator.
 */
function showTypingIndicator() {
    const chatBody = document.getElementById('chat-body');
    const indicator = document.createElement('div');
    indicator.className = 'typing-indicator';
    indicator.id = 'typing-indicator';
    indicator.innerHTML = `
        <div class="typing-dots">
            <span></span><span></span><span></span>
        </div>
        <span class="typing-label">WeNews AI is thinking...</span>
    `;
    chatBody.appendChild(indicator);
    chatBody.scrollTop = chatBody.scrollHeight;
    return indicator;
}

/**
 * Remove the typing indicator.
 */
function removeTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) indicator.remove();
}

/**
 * Hide welcome card and suggestion chips after first message.
 */
function hideWelcome() {
    const welcome = document.getElementById('welcome-card');
    const chips = document.getElementById('suggestion-chips');
    if (welcome) welcome.style.display = 'none';
    if (chips) chips.classList.add('hidden');
}

/**
 * Set the status badge state: 'online', 'processing', 'error'
 */
function setStatus(state) {
    const badge = document.getElementById('status-badge');
    const text = badge.querySelector('.status-text');
    badge.className = 'status-badge';

    if (state === 'processing') {
        badge.classList.add('processing');
        text.textContent = 'Processing';
    } else if (state === 'error') {
        badge.classList.add('error');
        text.textContent = 'Error';
        setTimeout(() => setStatus('online'), 4000);
    } else {
        text.textContent = 'Online';
    }
}

// ═══════════════════════════════════════════════════════════════
// Chat Submission
// ═══════════════════════════════════════════════════════════════

async function handleSubmit(event) {
    event.preventDefault();

    const input = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const query = input.value.trim();

    if (!query) return;

    // Hide welcome state
    hideWelcome();

    // Show user message
    appendMessage(query, 'user-msg');
    input.value = '';

    // Lock UI
    input.disabled = true;
    sendBtn.disabled = true;
    setStatus('processing');

    // Show typing indicator
    showTypingIndicator();

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: query,
                session_id: SESSION_ID,
            }),
        });

        removeTypingIndicator();

        if (!response.ok) {
            throw new Error(`Server responded with ${response.status}`);
        }

        const data = await response.json();
        appendMessage(data.output, 'agent-msg', true);
        setStatus('online');

    } catch (error) {
        removeTypingIndicator();
        appendMessage(
            '⚠️ Unable to reach the agent. Please check your connection and try again.',
            'agent-msg'
        );
        setStatus('error');
        console.error('WeNews Agent Error:', error);
    } finally {
        input.disabled = false;
        sendBtn.disabled = false;
        input.focus();
    }
}

/**
 * Handle suggestion chip clicks.
 */
function sendSuggestion(text) {
    const input = document.getElementById('user-input');
    input.value = text;
    document.getElementById('chat-form').requestSubmit();
}

// ═══════════════════════════════════════════════════════════════
// Keyboard Shortcuts
// ═══════════════════════════════════════════════════════════════

document.addEventListener('keydown', (e) => {
    // Escape to go back from chat to landing
    if (e.key === 'Escape') {
        const chatPage = document.getElementById('chat-page');
        if (chatPage && chatPage.classList.contains('active')) {
            navigateTo('landing-page');
        }
    }
});
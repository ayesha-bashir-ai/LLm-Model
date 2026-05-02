// Improved Chat functionality for Courage Is Calling Bot

class CourageChatUI {
    constructor() {
        this.currentSession = null;
        this.ttsEnabled = true;
        this.typingIndicator = null;
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.loadSessions();
        this.initVoice();
    }
    
    bindEvents() {
        document.getElementById('send-btn')?.addEventListener('click', () => this.sendMessage());
        document.getElementById('new-chat-btn')?.addEventListener('click', () => this.newChat());
        document.getElementById('mic-btn')?.addEventListener('click', () => this.startRecording());
        document.getElementById('tts-toggle')?.addEventListener('change', (e) => {
            this.ttsEnabled = e.target.checked;
        });
        
        const input = document.getElementById('message-input');
        input?.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
    }
    
    async sendMessage() {
        const input = document.getElementById('message-input');
        const sendBtn = document.getElementById('send-btn');
        const message = input.value.trim();
        if (!message) return;
        
        this.addMessage(message, 'user');
        input.value = '';
        input.focus();
        this.showTyping();
        sendBtn.disabled = true;
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: message,
                    session_id: this.currentSession
                })
            });
            
            if (!response.ok) throw new Error('Server error');
            
            const data = await response.json();
            this.hideTyping();
            this.addMessage(data.response || "No response from model", 'assistant');
            
            if (this.ttsEnabled) {
                this.speak(data.response);
            }
            
            this.currentSession = data.session_id;
        
        } catch (error) {
            console.error('Error:', error);
            this.hideTyping();
            this.addMessage("⚠️ Server error. Make sure backend is running.", 'assistant');
        } finally {
            sendBtn.disabled = false;
        }
    }
    
    addMessage(content, role) {
        const container = document.getElementById('chat-messages');
        const div = document.createElement('div');
        const time = new Date().toLocaleTimeString();
        div.className = `message ${role}`;
        div.innerHTML = `
            <div class="content">${this.escapeHtml(content)}</div>
            <div class="time">${time}</div>
        `;
        container.appendChild(div);
        container.scrollTop = container.scrollHeight;
    }
    
    showTyping() {
        const container = document.getElementById('chat-messages');
        this.typingIndicator = document.createElement('div');
        this.typingIndicator.className = 'message assistant';
        this.typingIndicator.innerHTML = '<div class="content">📖 Searching...</div>';
        container.appendChild(this.typingIndicator);
        container.scrollTop = container.scrollHeight;
    }
    
    hideTyping() {
        if (this.typingIndicator) {
            this.typingIndicator.remove();
            this.typingIndicator = null;
        }
    }
    
    async newChat() {
        this.currentSession = null;
        document.getElementById('chat-messages').innerHTML = '';
        this.addMessage("Welcome! I'm trained only on 'Courage Is Calling' by Ryan Holiday. What would you like to know about courage?", 'assistant');
        this.loadSessions();
    }
    
    async loadSessions() {
        try {
            const response = await fetch('/api/sessions');
            if (!response.ok) throw new Error();
            
            const sessions = await response.json();
            const list = document.getElementById('sessions-list');
            
            if (list) {
                list.innerHTML = sessions.map(s => `
                    <div class="session-item ${this.currentSession === s.id ? 'active' : ''}" onclick="chatUI.switchSession('${s.id}')">
                        <div class="session-name">${s.name}</div>
                        <div class="session-preview">${s.preview || 'New chat'}</div>
                    </div>
                `).join('');
            }
        } catch (error) {
            console.error('Failed to load sessions:', error);
        }
    }
    
    async switchSession(sessionId) {
        this.currentSession = sessionId;
        try {
            const response = await fetch(`/api/sessions/${sessionId}`);
            if (!response.ok) throw new Error();
            
            const messages = await response.json();
            const container = document.getElementById('chat-messages');
            container.innerHTML = '';
            
            messages.forEach(msg => {
                this.addMessage(msg.content, msg.role);
            });
            
            this.loadSessions();
        } catch (error) {
            console.error('Failed to load session:', error);
        }
    }
    
    initVoice() {
        if ('webkitSpeechRecognition' in window) {
            this.recognition = new webkitSpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            this.recognition.lang = 'en-US';
            
            this.recognition.onresult = (event) => {
                const text = event.results[0][0].transcript;
                document.getElementById('message-input').value = text;
                this.sendMessage();
            };

            this.recognition.onend = () => {
                document.getElementById('mic-btn')?.classList.remove('recording');
            };
        }
    }
    
    startRecording() {
        if (this.recognition) {
            this.recognition.start();
            document.getElementById('mic-btn')?.classList.add('recording');
        }
    }
    
    speak(text) {
        if ('speechSynthesis' in window && text) {
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.rate = 0.9;
            window.speechSynthesis.cancel();
            setTimeout(() => {
                window.speechSynthesis.speak(utterance);
            }, 100);
        }
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize
let chatUI;
document.addEventListener('DOMContentLoaded', () => {
    chatUI = new CourageChatUI();
});

/**
 * Session Management Frontend (UPDATED + SAFE VERSION)
 * Works with Courage Is Calling Chatbot backend
 */

class SessionManagerUI {
    constructor() {
        this.apiBase = "http://localhost:8000";
        this.currentSession = null;
        this.init();
    }

    async init() {
        await this.loadAllSessions();
        this.setupEventListeners();
    }

    // -----------------------------
    // LOAD ALL SESSIONS
    // -----------------------------
    async loadAllSessions() {
        try {
            const response = await fetch(`${this.apiBase}/sessions`);

            if (!response.ok) {
                throw new Error("Failed to fetch sessions");
            }

            const sessions = await response.json();
            this.renderSessionsList(sessions);

            return sessions;
        } catch (error) {
            console.error("❌ Error loading sessions:", error);
            return [];
        }
    }

    // -----------------------------
    // RENDER SIDEBAR
    // -----------------------------
    renderSessionsList(sessions) {
        const container = document.getElementById("sessions-list");
        if (!container) return;

        if (!sessions || sessions.length === 0) {
            container.innerHTML = `
                <div class="no-sessions">
                    No chats yet. Start a new conversation!
                </div>
            `;
            return;
        }

        container.innerHTML = sessions.map(session => `
            <div class="session-item ${this.currentSession === session.id ? 'active' : ''}" 
                 data-id="${session.id}">

                <div class="session-header">
                    <div class="session-name">
                        ${this.escapeHtml(session.name || "Untitled Chat")}
                    </div>
                </div>

                <div class="session-preview">
                    ${this.escapeHtml(session.preview || "New chat")}
                </div>

                <div class="session-meta">
                    <span>📝 ${session.messages ? session.messages.length : 0}</span>
                    <span class="session-time">
                        ${this.formatDate(session.updated_at)}
                    </span>
                </div>

            </div>
        `).join("");

        // Click events
        document.querySelectorAll(".session-item").forEach(item => {
            item.addEventListener("click", () => {
                this.loadSession(item.dataset.id);
            });
        });
    }

    // -----------------------------
    // LOAD SINGLE SESSION
    // -----------------------------
    async loadSession(sessionId) {
        try {
            const response = await fetch(`${this.apiBase}/sessions/${sessionId}`);

            if (!response.ok) {
                throw new Error("Failed to load session");
            }

            const session = await response.json();

            this.currentSession = sessionId;
            this.highlightActive(sessionId);

            this.displayMessages(session.messages || []);

        } catch (error) {
            console.error("❌ Error loading session:", error);
        }
    }

    // -----------------------------
    // DISPLAY MESSAGES
    // -----------------------------
    displayMessages(messages) {
        const container = document.getElementById("chat-messages");
        if (!container) return;

        container.innerHTML = messages.map(msg => `
            <div class="message ${msg.role}">
                <div class="content">
                    ${this.escapeHtml(msg.content)}
                </div>
                <div class="time">
                    ${this.formatTime(msg.timestamp)}
                </div>
            </div>
        `).join("");

        container.scrollTop = container.scrollHeight;
    }

    // -----------------------------
    // NEW SESSION
    // -----------------------------
    async createNewSession() {
        try {
            const response = await fetch(`${this.apiBase}/sessions`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                }
            });

            if (!response.ok) {
                throw new Error("Failed to create session");
            }

            const data = await response.json();

            this.currentSession = data.session_id;

            await this.loadAllSessions();

            return data.session_id;

        } catch (error) {
            console.error("❌ Error creating session:", error);
            return null;
        }
    }

    // -----------------------------
    // DELETE SESSION
    // -----------------------------
    async deleteSession(sessionId) {
        if (!confirm("Delete this chat?")) return;

        try {
            const response = await fetch(`${this.apiBase}/sessions/${sessionId}`, {
                method: "DELETE"
            });

            if (!response.ok) {
                throw new Error("Delete failed");
            }

            if (this.currentSession === sessionId) {
                this.currentSession = null;
                document.getElementById("chat-messages").innerHTML = "";
            }

            await this.loadAllSessions();

        } catch (error) {
            console.error("❌ Error deleting session:", error);
        }
    }

    // -----------------------------
    // UI HELPERS
    // -----------------------------
    highlightActive(sessionId) {
        document.querySelectorAll(".session-item").forEach(item => {
            item.classList.toggle("active", item.dataset.id === sessionId);
        });
    }

    escapeHtml(text) {
        const div = document.createElement("div");
        div.textContent = text;
        return div.innerHTML;
    }

    formatDate(dateStr) {
        if (!dateStr) return "";
        return new Date(dateStr).toLocaleString();
    }

    formatTime(dateStr) {
        if (!dateStr) return "";
        return new Date(dateStr).toLocaleTimeString();
    }

    // -----------------------------
    // EVENTS
    // -----------------------------
    setupEventListeners() {
        const newChatBtn = document.getElementById("new-chat-btn");
        if (newChatBtn) {
            newChatBtn.addEventListener("click", () => {
                this.createNewSession();
            });
        }

        const refreshBtn = document.getElementById("refresh-sessions");
        if (refreshBtn) {
            refreshBtn.addEventListener("click", () => {
                this.loadAllSessions();
            });
        }
    }
}

// Initialize
document.addEventListener("DOMContentLoaded", () => {
    window.sessionUI = new SessionManagerUI();
});
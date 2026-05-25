"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
Object.defineProperty(exports, "__esModule", { value: true });
exports.activate = activate;
exports.deactivate = deactivate;
const vscode = __importStar(require("vscode"));
const net = __importStar(require("net"));
const path = __importStar(require("path"));
const os_1 = require("os");
class NEOAIExtension {
    constructor(context) {
        this.isVoiceActive = false;
        this.context = context;
        this.outputChannel = vscode.window.createOutputChannel('NEO AI');
        this.statusBar = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 100);
        this.setupStatusBar();
    }
    activate() {
        // Register commands
        this.context.subscriptions.push(vscode.commands.registerCommand('neo.startChat', () => this.openChatPanel()), vscode.commands.registerCommand('neo.voiceCommand', () => this.handleVoice()), vscode.commands.registerCommand('neo.toggleVoice', () => this.toggleVoiceMode()), vscode.commands.registerCommand('neo.systemControl', () => this.systemControlMenu()), vscode.commands.registerCommand('neo.screenshot', () => this.takeScreenshot()), vscode.commands.registerCommand('neo.runTool', () => this.runToolMenu()), vscode.commands.registerCommand('neo.status', () => this.showStatus()), vscode.commands.registerCommand('neo.openSettings', () => this.openSettings()), vscode.commands.registerCommand('neo.listModels', () => this.listModels()), vscode.commands.registerCommand('neo.openFileInEditor', (filePath, line) => this.openFileInEditor(filePath, line)), vscode.commands.registerCommand('neo.runInTerminal', (command) => this.runInTerminal(command)));
        // Show status bar
        this.statusBar.show();
        this.outputChannel.appendLine('✅ NEO AI Extension activated');
    }
    setupStatusBar() {
        this.statusBar.command = 'neo.startChat';
        this.statusBar.text = '$(mic) NEO AI';
        this.statusBar.tooltip = 'Click to chat with NEO or use Ctrl+Shift+V for voice';
    }
    /**
     * Send command to NEO daemon via Unix socket
     */
    sendCommand(cmd) {
        return new Promise((resolve) => {
            try {
                const socketPath = path.join((0, os_1.homedir)(), '.neo', 'neo_ai.sock');
                const socket = net.createConnection(socketPath);
                let dataReceived = '';
                socket.on('connect', () => {
                    socket.write(JSON.stringify(cmd) + '\n');
                });
                socket.on('data', (data) => {
                    dataReceived += data.toString();
                    try {
                        const response = JSON.parse(dataReceived);
                        socket.destroy();
                        resolve(response);
                    }
                    catch (e) {
                        // Wait for more data
                    }
                });
                socket.on('error', (err) => {
                    socket.destroy();
                    resolve({
                        success: false,
                        error: `Connection error: ${err.message}. Make sure NEO daemon is running.`
                    });
                });
                socket.on('close', () => {
                    if (dataReceived) {
                        try {
                            const response = JSON.parse(dataReceived);
                            resolve(response);
                        }
                        catch (e) {
                            resolve({ success: false, error: 'Invalid response from daemon' });
                        }
                    }
                });
                setTimeout(() => {
                    socket.destroy();
                    resolve({ success: false, error: 'Connection timeout' });
                }, 10000);
            }
            catch (err) {
                resolve({ success: false, error: `Error: ${err}` });
            }
        });
    }
    /**
     * Open chat webview panel
     */
    async openChatPanel() {
        if (this.chatPanel) {
            this.chatPanel.reveal();
            return;
        }
        this.chatPanel = vscode.window.createWebviewPanel('neoChatPanel', 'NEO AI Chat', vscode.ViewColumn.Beside, { enableScripts: true, retainContextWhenHidden: true });
        this.chatPanel.webview.html = this.getChatPanelHTML();
        this.chatPanel.webview.onDidReceiveMessage(async (message) => {
            if (message.command === 'chat') {
                this.statusBar.text = '$(loading) NEO...';
                const response = await this.sendCommand({
                    action: 'chat',
                    message: message.text,
                    source: 'vscode-webview',
                });
                this.statusBar.text = '$(mic) NEO AI';
                this.chatPanel?.webview.postMessage({
                    type: 'response',
                    data: response,
                });
            }
            else if (message.command === 'voice') {
                this.statusBar.text = '$(record) NEO: Listening...';
                const response = await this.sendCommand({
                    action: 'voice',
                    timeout: 15,
                    source: 'vscode-webview',
                });
                this.statusBar.text = '$(mic) NEO AI';
                this.chatPanel?.webview.postMessage({
                    type: 'voice-response',
                    data: response,
                });
            }
        });
        this.chatPanel.onDidDispose(() => {
            this.chatPanel = undefined;
        });
        this.outputChannel.appendLine('💬 Chat panel opened');
    }
    /**
     * Handle voice command
     */
    async handleVoice() {
        if (this.isVoiceActive) {
            vscode.window.showWarningMessage('Voice command already in progress');
            return;
        }
        this.isVoiceActive = true;
        this.statusBar.text = '$(record) NEO: Listening...';
        const response = await this.sendCommand({
            action: 'voice',
            timeout: 15,
            source: 'vscode',
        });
        this.isVoiceActive = false;
        this.statusBar.text = '$(mic) NEO AI';
        if (response.success) {
            this.outputChannel.appendLine(`🎤 You: ${response.transcribed_text}`);
            this.outputChannel.appendLine(`🤖 NEO: ${response.response}`);
            vscode.window.showInformationMessage(`NEO: ${response.response?.substring(0, 80)}...`, 'Show Full', 'Run', 'Dismiss').then(selection => {
                if (selection === 'Show Full') {
                    this.outputChannel.show();
                }
            });
        }
        else {
            this.outputChannel.appendLine(`❌ Voice error: ${response.error}`);
            vscode.window.showErrorMessage(`NEO Voice Error: ${response.error}`);
        }
    }
    /**
     * Toggle voice mode
     */
    toggleVoiceMode() {
        const isEnabled = vscode.workspace.getConfiguration('neo').get('voiceEnabled', true);
        vscode.workspace.getConfiguration('neo').update('voiceEnabled', !isEnabled);
        vscode.window.showInformationMessage(`Voice mode ${!isEnabled ? 'enabled' : 'disabled'}`);
    }
    /**
     * System control menu
     */
    async systemControlMenu() {
        const choice = await vscode.window.showQuickPick([
            { label: '$(arrow-up) Volume Up', action: 'vol_up' },
            { label: '$(arrow-down) Volume Down', action: 'vol_down' },
            { label: '$(mute) Mute Volume', action: 'vol_mute' },
            { label: '$(brightness) Brightness Up', action: 'bright_up' },
            { label: '$(brightness) Brightness Down', action: 'bright_down' },
            { label: '$(camera) Take Screenshot', action: 'screenshot' },
        ], { placeHolder: 'Select system action' });
        if (choice) {
            const response = await this.sendCommand({
                action: 'system_control',
                control_action: choice.action,
                source: 'vscode',
            });
            if (response.success) {
                this.outputChannel.appendLine(`✅ ${choice.label}`);
            }
            else {
                vscode.window.showErrorMessage(`Failed: ${response.error}`);
            }
        }
    }
    /**
     * Take screenshot
     */
    async takeScreenshot() {
        const response = await this.sendCommand({
            action: 'system_control',
            control_action: 'screenshot',
            source: 'vscode',
        });
        if (response.success) {
            const screenshotPath = '/tmp/neo_snap.png';
            vscode.window.showInformationMessage(`Screenshot saved to ${screenshotPath}`, 'Open').then(selection => {
                if (selection === 'Open') {
                    vscode.commands.executeCommand('vscode.open', vscode.Uri.file(screenshotPath));
                }
            });
        }
        else {
            vscode.window.showErrorMessage(`Screenshot failed: ${response.error}`);
        }
    }
    /**
     * Run tool menu
     */
    async runToolMenu() {
        const tools = [
            { label: '🔍 List Processes', tool: 'list_processes' },
            { label: '📁 List Directory', tool: 'list_dir' },
            { label: '📊 System Info', tool: 'get_system_info' },
            { label: '🌐 Network Info', tool: 'get_network_info' },
            { label: '💬 Custom Command', tool: 'shell' },
        ];
        const choice = await vscode.window.showQuickPick(tools, { placeHolder: 'Select tool to run' });
        if (!choice)
            return;
        if (choice.tool === 'list_dir') {
            const dir = await vscode.window.showInputBox({
                placeHolder: 'Enter directory path (e.g., ~)',
                value: '~',
            });
            if (dir) {
                this.executeTool(choice.tool, { path: dir });
            }
        }
        else if (choice.tool === 'shell') {
            const cmd = await vscode.window.showInputBox({
                placeHolder: 'Enter command to run',
            });
            if (cmd) {
                this.executeTool(choice.tool, { command: cmd });
            }
        }
        else {
            this.executeTool(choice.tool, {});
        }
    }
    /**
     * Execute a tool
     */
    async executeTool(tool, params) {
        this.statusBar.text = '$(loading) Running...';
        const response = await this.sendCommand({
            action: 'run_tool',
            tool: tool,
            params: params,
            source: 'vscode',
        });
        this.statusBar.text = '$(mic) NEO AI';
        if (response.success) {
            this.outputChannel.appendLine(`✅ ${tool}`);
            this.outputChannel.appendLine(response.output ?? response.response ?? '');
            this.outputChannel.show();
        }
        else {
            vscode.window.showErrorMessage(`Tool failed: ${response.error}`);
        }
    }
    /**
     * Show status
     */
    async showStatus() {
        const response = await this.sendCommand({
            action: 'status',
            source: 'vscode',
        });
        if (response.success) {
            this.outputChannel.appendLine('=== NEO Status ===');
            this.outputChannel.appendLine(JSON.stringify(response, null, 2));
            this.outputChannel.show();
            vscode.window.showInformationMessage('NEO status shown in output panel');
        }
        else {
            vscode.window.showErrorMessage(`Status check failed: ${response.error}`);
        }
    }
    /**
     * Open settings
     */
    openSettings() {
        vscode.commands.executeCommand('workbench.action.openSettings', '@ext:neo');
    }
    /**
     * List available models
     */
    async listModels() {
        vscode.window.showInformationMessage('Available models: qwen2.5-coder, llama2, mistral', 'Configure').then(selection => {
            if (selection === 'Configure') {
                this.openSettings();
            }
        });
    }
    /**
     * Open file in editor
     */
    async openFileInEditor(filePath, line = 1) {
        const uri = vscode.Uri.file(filePath);
        const document = await vscode.workspace.openTextDocument(uri);
        const editor = await vscode.window.showTextDocument(document);
        if (line > 1) {
            const linePos = new vscode.Position(line - 1, 0);
            editor.selection = new vscode.Selection(linePos, linePos);
            editor.revealRange(new vscode.Range(linePos, linePos));
        }
    }
    /**
     * Run command in terminal
     */
    runInTerminal(command) {
        const terminal = vscode.window.createTerminal('NEO');
        terminal.show();
        terminal.sendText(command);
    }
    /**
     * Get HTML for chat panel
     */
    getChatPanelHTML() {
        return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>NEO AI Chat</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto Mono', sans-serif;
      color: #e0e0e0;
      background: #1e1e1e;
      height: 100vh;
      display: flex;
      flex-direction: column;
    }
    header {
      background: #252526;
      padding: 12px 16px;
      border-bottom: 1px solid #404040;
    }
    header h2 {
      font-size: 14px;
      font-weight: 600;
      margin: 0;
    }
    #chat-container {
      flex: 1;
      overflow-y: auto;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .message {
      display: flex;
      gap: 8px;
      animation: slideIn 0.3s ease-out;
    }
    .message.user {
      justify-content: flex-end;
    }
    .message-content {
      max-width: 75%;
      padding: 10px 12px;
      border-radius: 6px;
      word-wrap: break-word;
      font-size: 13px;
      line-height: 1.4;
    }
    .user .message-content {
      background: #0e639c;
      color: #ffffff;
    }
    .ai .message-content {
      background: #1e3a5f;
      color: #e0e0e0;
      border: 1px solid #0e639c;
    }
    .controls {
      padding: 12px 16px;
      border-top: 1px solid #404040;
      background: #252526;
      display: flex;
      gap: 8px;
    }
    #chat-input {
      flex: 1;
      padding: 8px 12px;
      border: 1px solid #404040;
      background: #1e1e1e;
      color: #e0e0e0;
      border-radius: 4px;
      font-size: 13px;
      font-family: inherit;
    }
    #chat-input:focus {
      outline: none;
      border-color: #0e639c;
      background: #252526;
    }
    button {
      padding: 8px 12px;
      background: #0e639c;
      color: #ffffff;
      border: none;
      border-radius: 4px;
      cursor: pointer;
      font-size: 13px;
      font-weight: 500;
      transition: background 0.2s;
    }
    button:hover {
      background: #1177bb;
    }
    button.voice {
      width: 40px;
      padding: 8px;
      background: #ff6b6b;
    }
    button.voice:hover {
      background: #ff8585;
    }
    @keyframes slideIn {
      from {
        opacity: 0;
        transform: translateY(10px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }
    .timestamp {
      font-size: 11px;
      opacity: 0.6;
      margin-top: 4px;
    }
  </style>
</head>
<body>
  <header>
    <h2>🤖 NEO AI Assistant</h2>
  </header>
  
  <div id="chat-container"></div>
  
  <div class="controls">
    <input type="text" id="chat-input" placeholder="Type message... (Ctrl+Enter to send)" />
    <button onclick="sendChat()">Send</button>
    <button class="voice" onclick="sendVoice()" title="Voice Input">🎤</button>
  </div>

  <script>
    const vscode = acquireVsCodeApi();
    const chatContainer = document.getElementById('chat-container');
    const chatInput = document.getElementById('chat-input');

    function addMessage(text, isUser) {
      const msg = document.createElement('div');
      msg.className = 'message ' + (isUser ? 'user' : 'ai');
      msg.innerHTML = '<div class="message-content">' + escapeHtml(text) + 
                      '<div class="timestamp">' + new Date().toLocaleTimeString() + '</div></div>';
      chatContainer.appendChild(msg);
      chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    function escapeHtml(text) {
      const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
      };
      return text.replace(/[&<>"']/g, m => map[m]);
    }

    function sendChat() {
      const text = chatInput.value.trim();
      if (!text) return;
      
      addMessage(text, true);
      chatInput.value = '';
      
      vscode.postMessage({
        command: 'chat',
        text: text
      });
    }

    function sendVoice() {
      addMessage('🎤 Recording...', true);
      vscode.postMessage({ command: 'voice' });
    }

    chatInput.addEventListener('keypress', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendChat();
      }
    });

    window.addEventListener('message', (e) => {
      const msg = e.data;
      if (msg.type === 'response') {
        if (msg.data.success) {
          addMessage(msg.data.response ?? 'Done', false);
        } else {
          addMessage('Error: ' + msg.data.error, false);
        }
      } else if (msg.type === 'voice-response') {
        if (msg.data.success) {
          addMessage(msg.data.transcribed_text ?? 'Voice recognized', true);
          addMessage(msg.data.response ?? 'Processing...', false);
        } else {
          addMessage('Voice error: ' + msg.data.error, false);
        }
      }
    });

    chatInput.focus();
  </script>
</body>
</html>`;
    }
}
/**
 * Activate extension
 */
function activate(context) {
    const neoExtension = new NEOAIExtension(context);
    neoExtension.activate();
}
function deactivate() { }

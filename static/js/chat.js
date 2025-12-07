// Translation config - loaded from environment or disabled if not configured
// Note: For production, these should be fetched from a backend API
const TRANSLATION_ENABLED = false; // Set to true and configure keys for translation
const subscriptionKey = ""; // Add your Azure Translator key here or fetch from backend
const endpoint = "https://api.cognitive.microsofttranslator.com";
const region = "centralindia";

const chatMessages = document.getElementById('chat-messages');
const userInput = document.getElementById('user-input');

userInput.addEventListener('keypress', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// Dark mode toggle handler with visual feedback
document.getElementById('darkModeToggle').addEventListener('click', () => {
    document.documentElement.classList.toggle('dark');
    const isDark = document.documentElement.classList.contains('dark');
    localStorage.setItem('darkMode', isDark);
    document.getElementById('darkModeToggle').classList.toggle('bg-gray-700', isDark);
    document.getElementById('darkModeToggle').classList.toggle('bg-gray-200', !isDark);
});

// Fix recognition initialization
let recognition = null;

function setupSpeechRecognition() {
    try {
        recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = 'en-US';

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            userInput.value = transcript;
            document.getElementById('micButton').classList.remove('recording');
        };

        recognition.onend = () => {
            document.getElementById('micButton').classList.remove('recording');
        };

        recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            document.getElementById('micButton').classList.remove('recording');
        };
    } catch (e) {
        console.error('Speech recognition not supported:', e);
    }
}

document.getElementById('micButton').addEventListener('click', () => {
    if (!recognition) setupSpeechRecognition();
    const micBtn = document.getElementById('micButton');
    micBtn.classList.add('recording');
    recognition.start();
});

function formatSources(sources) {
    if (!sources || !Array.isArray(sources)) return '';
    
    return sources.map(source => {
        const file = source.file || 'Unknown';
        const score = source.score ? (source.score * 100).toFixed(0) : null;
        return `
            <div class="source-item">
                <div class="source-file">
                    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
                    </svg>
                    <span>${file}</span>
                </div>
                ${score ? `<span class="source-score">${score}%</span>` : ''}
            </div>
        `;
    }).join('');
}

function createMessageElement(content, type, sources = []) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    
    if (type === 'user') {
        messageDiv.innerHTML = `
            <div class="message-content"></div>
            <div class="message-avatar">
                <svg class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
                </svg>
            </div>
        `;
    } else {
        messageDiv.innerHTML = `
            <div class="message-avatar">
                <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
                </svg>
            </div>
            <div class="message-wrapper">
                <div class="message-content"></div>
            </div>
        `;
    }
    
    const contentDiv = messageDiv.querySelector('.message-content');
    contentDiv.textContent = content;

    // Add sources section if available (only for bot messages)
    if (type === 'bot' && sources && sources.length > 0) {
        const wrapper = messageDiv.querySelector('.message-wrapper');
        const sourcesDiv = document.createElement('div');
        sourcesDiv.className = 'sources';
        sourcesDiv.innerHTML = `
            <div class="sources-title">Sources</div>
            ${formatSources(sources)}
        `;
        wrapper.appendChild(sourcesDiv);
    }

    return messageDiv;
}

async function translateContent(element) {
    const toLang = document.getElementById('translateTo').value;
    const text = element.textContent;
    element.classList.add('loading');

    try {
        const response = await fetch(`${endpoint}/translate?api-version=3.0&to=${toLang}`, {
            method: 'POST',
            headers: {
                'Ocp-Apim-Subscription-Key': subscriptionKey,
                'Ocp-Apim-Subscription-Region': region,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify([{ Text: text }])
        });

        if (!response.ok) throw new Error('Translation failed');
        
        const data = await response.json();
        element.textContent = data[0].translations[0].text;
    } catch (error) {
        console.error('Translation error:', error);
        alert('Translation failed. Please try again.');
    } finally {
        element.classList.remove('loading');
    }
}

function speakContent(text) {
    // Cancel any ongoing speech
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    const toLang = document.getElementById('translateTo').value;
    
    // Wait for voices to load
    window.speechSynthesis.onvoiceschanged = () => {
        const voices = window.speechSynthesis.getVoices();
        const voice = voices.find(v => v.lang.startsWith(toLang)) || voices[0];
        utterance.voice = voice;
        utterance.lang = toLang;
        window.speechSynthesis.speak(utterance);
    };

    // Try speaking immediately in case voices are already loaded
    const voices = window.speechSynthesis.getVoices();
    if (voices.length > 0) {
        const voice = voices.find(v => v.lang.startsWith(toLang)) || voices[0];
        utterance.voice = voice;
        utterance.lang = toLang;
        window.speechSynthesis.speak(utterance);
    }
}

// Create thinking animation
function createThinkingAnimation() {
    const thinkingDiv = document.createElement('div');
    thinkingDiv.className = 'thinking';
    thinkingDiv.innerHTML = `
        <div class="thinking-avatar">
            <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
            </svg>
        </div>
        <div class="thinking-dots">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;
    return thinkingDiv;
}

async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;
    
    userInput.value = '';
    const userDiv = createMessageElement(message, 'user');
    chatMessages.appendChild(userDiv);
    
    // Add thinking animation
    const thinkingDiv = createThinkingAnimation();
    chatMessages.appendChild(thinkingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    try {
        const response = await fetch('/ask', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            body: JSON.stringify({ question: message })
        });

        if (!response.ok) throw new Error(`Server error: ${response.status}`);
        
        // Remove thinking animation before showing response
        chatMessages.removeChild(thinkingDiv);
        
        const reader = response.body.getReader();
        let accumulatedResponse = '';
        let botDiv = createMessageElement('', 'bot');
        
        // Remove previous loading/thinking animations if they exist
        const existingThinking = chatMessages.querySelector('.thinking');
        if (existingThinking) {
            chatMessages.removeChild(existingThinking);
        }
        
        chatMessages.appendChild(botDiv);
        const messageContent = botDiv.querySelector('.message-content');

        while (true) {
            const {done, value} = await reader.read();
            if (done) break;
            
            const chunk = new TextDecoder().decode(value);
            accumulatedResponse += chunk;
            
            // Try to extract main text and sources
            try {
                // Find the last occurrence of "SOURCES:"
                const sourcesIndex = accumulatedResponse.lastIndexOf('SOURCES:');
                
                if (sourcesIndex !== -1) {
                    // Split the response into main text and sources
                    const mainText = accumulatedResponse.substring(0, sourcesIndex).trim();
                    const sourcesText = accumulatedResponse.substring(sourcesIndex + 8).trim();
                    
                    // Parse sources JSON if possible
                    try {
                        const sources = JSON.parse(sourcesText);
                        messageContent.textContent = mainText;
                        
                        // Update or create sources section
                        let sourcesDiv = botDiv.querySelector('.sources');
                        if (!sourcesDiv) {
                            sourcesDiv = document.createElement('div');
                            sourcesDiv.className = 'sources mt-2 text-left text-sm';
                            botDiv.appendChild(sourcesDiv);
                        }
                        sourcesDiv.innerHTML = `
                            <div class="font-medium mb-1">Sources:</div>
                            ${formatSources(sources)}
                        `;
                    } catch (e) {
                        // If JSON parsing fails, show everything in main content
                        messageContent.textContent = accumulatedResponse;
                    }
                } else {
                    // If no sources marker found, show everything in main content
                    messageContent.textContent = accumulatedResponse;
                }
            } catch (e) {
                messageContent.textContent = accumulatedResponse;
            }
            
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
    } catch (error) {
        // Remove thinking animation on error
        chatMessages.removeChild(thinkingDiv);
        console.error('Error:', error);
        const errorDiv = createMessageElement(`Error: ${error.message || 'Failed to get response'}`, 'bot error');
        chatMessages.appendChild(errorDiv);
    }
    
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Add event listeners when the document loads
document.addEventListener('DOMContentLoaded', function() {
    const userInput = document.getElementById('user-input');
    const sendButton = document.getElementById('sendButton');

    // Handle Enter key press
    userInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Handle send button click
    sendButton.addEventListener('click', sendMessage);
});

// Initialize
setupSpeechRecognition();

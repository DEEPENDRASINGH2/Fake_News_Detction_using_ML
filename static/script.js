/* ===============================
   SPEECH SYNTHESIS – GLOBALS
================================ */
let synth = window.speechSynthesis;
let voices = [];
let utterance = null;
let isReading = false;

/* ===============================
   LOAD AVAILABLE VOICES
================================ */
function loadVoices() {
    voices = synth.getVoices();
}

// Chrome / Edge: voices async load hoti hain
if (speechSynthesis.onvoiceschanged !== undefined) {
    speechSynthesis.onvoiceschanged = loadVoices;
}

// Initial load (Firefox / others)
loadVoices();

/* ===============================
   MAIN TOGGLE FUNCTION
================================ */
function toggleRead() {
    let btn = document.getElementById("voiceBtn");
    let textarea = document.getElementById("newsInput");
    let readerBox = document.getElementById("readerBox");
    let langSelect = document.getElementById("languageSelect");

    if (!btn || !textarea || !readerBox || !langSelect) {
        console.error("Required HTML elements not found");
        return;
    }

    let lang = langSelect.value;

    /* =====================
       STOP READING
    ===================== */
    if (isReading) {
        synth.cancel();
        isReading = false;
        btn.innerText = "▶️ Read News";
        readerBox.style.display = "none";
        textarea.style.display = "block";
        return;
    }

    /* =====================
       START READING
    ===================== */
    let text = textarea.value.trim();
    if (!text) return;

    // Hard reset (avoid double audio)
    synth.cancel();

    /* =====================
       PREPARE READER BOX
    ===================== */
    let words = text.split(" ");
    readerBox.innerHTML = words
        .map(word => `<span class="word">${word}</span>`)
        .join(" ");

    let spans = document.querySelectorAll(".word");
    let index = 0;

    /* =====================
       CREATE UTTERANCE
    ===================== */
    utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = lang;
    utterance.rate = 1;
    utterance.pitch = 1;

    /* =====================
       FORCE CORRECT VOICE
    ===================== */
    let selectedVoice =
        voices.find(v => v.lang === lang) ||
        voices.find(v => v.lang.startsWith(lang.split("-")[0]));

    if (selectedVoice) {
        utterance.voice = selectedVoice;
    } else {
        console.warn("No exact voice found for:", lang, "Using default voice");
    }

    /* =====================
       WORD HIGHLIGHT LOGIC
    ===================== */
    utterance.onboundary = function (event) {
        if (event.name === "word" && index < spans.length) {
            spans.forEach(w => w.classList.remove("active"));
            spans[index].classList.add("active");

            // Cursor-like auto scroll
            spans[index].scrollIntoView({
                behavior: "smooth",
                block: "center"
            });

            index++;
        }
    };

    /* =====================
       WHEN SPEECH ENDS
    ===================== */
    utterance.onend = function () {
        isReading = false;
        btn.innerText = "▶️ Read News";
        readerBox.style.display = "none";
        textarea.style.display = "block";
    };

    utterance.onerror = function () {
        isReading = false;
        btn.innerText = "▶️ Read News";
        readerBox.style.display = "none";
        textarea.style.display = "block";
    };

    /* =====================
       UI TOGGLE + START
    ===================== */
    textarea.style.display = "none";
    readerBox.style.display = "block";
    isReading = true;
    btn.innerText = "⏹ Stop Reading";

    synth.speak(utterance);
}

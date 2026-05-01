function toggleTheme() {
    document.body.classList.toggle("light");
}

function searchBackend() {
    const query = document.getElementById('query').value.trim();
    if (!query) return;

    const startTime = performance.now();
    const statusText = document.getElementById('statusText');
    const container = document.getElementById('results');

    statusText.textContent = "";
    container.innerHTML = "";

    fetch(`/search?q=${encodeURIComponent(query)}`)
        .then(res => res.json())
        .then(data => {
            const endTime = performance.now();
            const timeTaken = ((endTime - startTime) / 1000).toFixed(2);

            displayWithDeezer(data, timeTaken);
        })
        .catch(() => {
            statusText.textContent = "Error fetching results.";
        });
}

function displayWithDeezer(results, timeTaken) {
    const container = document.getElementById('results');
    const statusText = document.getElementById('statusText');

    let validCount = 0;

    results.forEach(item => {
        const song = item.song || "";
        const artist = item.artist || "";

        fetchDeezerMedia(song, artist).then(track => {

            if (!track) return;

            validCount++;

            const card = document.createElement("div");
            card.className = "result-item";

            card.innerHTML = `
                <img src="${track.album.cover_medium}">
                <h3>${track.title}</h3>
                <p>${track.artist.name}</p>
                <audio controls src="${track.preview}"></audio>
            `;

            container.appendChild(card);
        });
    });

    setTimeout(() => {
        statusText.textContent = `Found ${validCount} playable results in ${timeTaken}s`;

        if (validCount === 0) {
            container.innerHTML = `<p style="text-align:center;">No playable results found 🎧</p>`;
        }
    }, 1000);
}

function fetchDeezerMedia(song, artist) {
    return new Promise(resolve => {
        const callback = 'cb_' + Math.random().toString(36).substring(2);

        window[callback] = function (res) {
            if (res && res.data && res.data.length > 0) {
                resolve(res.data[0]);
            } else {
                resolve(null);
            }

            delete window[callback];
            script.remove();
        };

        const script = document.createElement("script");
        script.src = `https://api.deezer.com/search?q=${encodeURIComponent(song + ' ' + artist)}&output=jsonp&callback=${callback}`;
        document.body.appendChild(script);
    });
}

let recognition;
let isListening = false;

function toggleMic() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Your browser does not support speech recognition.");
        return;
    }

    if (!recognition) {
        recognition = new SpeechRecognition();

        recognition.continuous = false;      // important for search use case
        recognition.interimResults = true;   // 🔥 improved feedback
        recognition.lang = "en-US";

        recognition.onresult = function (event) {
            let transcript = "";

            for (let i = event.resultIndex; i < event.results.length; i++) {
                transcript += event.results[i][0].transcript;
            }

            document.getElementById('query').value = transcript;

            // Only search when final result arrives
            if (event.results[event.results.length - 1].isFinal) {
                searchBackend();
            }
        };

        recognition.onerror = function (event) {
            console.error("Speech error:", event.error);
        };

        recognition.onend = function () {
            isListening = false;
            updateMicUI(false);
        };
    }

    try {
        if (!isListening) {
            recognition.start();
            isListening = true;
            updateMicUI(true);
        } else {
            recognition.stop();
            isListening = false;
            updateMicUI(false);
        }
    } catch (e) {
        console.error("Mic start error:", e);
    }
}

function updateMicUI(active) {
    const micBtn = document.getElementById("micBtn");

    if (!micBtn) return;

    micBtn.style.background = active ? "#ff4d4d" : "";
    micBtn.style.color = active ? "white" : "";
    micBtn.textContent = active ? "🎤 Listening..." : "🎤 Mic";
}
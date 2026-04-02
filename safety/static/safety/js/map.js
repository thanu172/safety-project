document.addEventListener('DOMContentLoaded', function() {

    // ---------------- MAP SETUP ----------------
    const hydLat = 17.3850;
    const hydLng = 78.4867;

    const bounds = L.latLngBounds(
        L.latLng(17.1, 78.2),
        L.latLng(17.6, 78.7)
    );

    const map = L.map('map', {
        maxBounds: bounds,
        maxBoundsViscosity: 1.0
    }).setView([hydLat, hydLng], 12);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        minZoom: 11,
        maxZoom: 18
    }).addTo(map);

    // ---------------- GLOBALS ----------------
    let heatmapLayer = null;
    let currentMarker = null;

    // ---------------- WEIGHT FUNCTION ----------------
    function getWeight(type) {
        switch(type) {
            case "murder": return 1.0;
            case "harassment": return 0.8;
            case "accident": return 0.6;
            case "theft": return 0.4;
            default: return 0.2;
        }
    }

    // ---------------- MAP CLICK ----------------
    map.on('click', function(e) {
        const lat = e.latlng.lat;
        const lng = e.latlng.lng;

        // Marker
        if (currentMarker) map.removeLayer(currentMarker);
        currentMarker = L.marker([lat, lng]).addTo(map);

        // Zoom for visibility
        map.setView([lat, lng], 15);

        // Fetch and Update
        fetchLocationInfo(lat, lng);
    });

    // ---------------- FETCH LOCATION INFO ----------------
    async function fetchLocationInfo(lat, lng) {
        try {
            const res = await fetch(`/api/incidents/?lat=${lat}&lng=${lng}&radius=2`);
            const data = await res.json();

            // ---------------- UI UPDATE ----------------
            document.getElementById('location-name').innerText =
                `Location: ${lat.toFixed(4)}, ${lng.toFixed(4)}`;
            document.getElementById('location-coords').innerText = "Within 2km radius";

            const scoreVal = document.getElementById('danger-score-val');
            scoreVal.innerText = data.danger_score;

            const badge = document.getElementById('safety-badge');
            badge.classList.remove('hidden','bg-green-500','bg-yellow-500','bg-red-500');
            badge.innerText = data.safety_label;

            if (data.safety_label === 'Safe') {
                badge.classList.add('bg-green-500','text-white');
                scoreVal.className = 'text-3xl font-bold text-green-600';
            } else if (data.safety_label === 'Moderate') {
                badge.classList.add('bg-yellow-500','text-white');
                scoreVal.className = 'text-3xl font-bold text-yellow-600';
            } else {
                badge.classList.add('bg-red-500','text-white');
                scoreVal.className = 'text-3xl font-bold text-red-600';
            }

            // ---------------- INCIDENT LIST ----------------
            const list = document.getElementById('incidents-list');
            list.innerHTML = '';
            if (!data.incidents || data.incidents.length === 0) {
                list.innerHTML = "<p>No incidents</p>";
            } else {
                data.incidents.forEach(inc => {
                    const div = document.createElement('div');
                    div.innerHTML = `<b>${inc.type}</b> (${inc.time})`;
                    list.appendChild(div);
                });
            }

            // Add to AI Chat history
            addChatMessage('bot', data.ai_message);

            // ---------------- HEATMAP ----------------
            if (heatmapLayer) {
                map.removeLayer(heatmapLayer);
                heatmapLayer = null;
            }

            if (data.incidents && data.incidents.length > 0) {
                const heatData = data.incidents.map(i => [
                    i.latitude,
                    i.longitude,
                    getWeight(i.type)
                ]);

                heatmapLayer = L.heatLayer(heatData, {
                    radius: 60,
                    blur: 30,
                    maxZoom: 17,
                    gradient: {
                        0.2: 'green',
                        0.5: 'yellow',
                        0.8: 'orange',
                        1.0: 'red'
                    }
                }).addTo(map);
            }

        } catch (err) {
            console.error("Error fetching incidents:", err);
        }
    }

    // ---------------- AI ASSISTANT CHAT ----------------
    function addChatMessage(role, text) {
        const chatContent = document.getElementById('chat-content');
        if (!chatContent) return;
        const msg = document.createElement('div');
        msg.className = role === 'bot'
            ? 'bg-slate-100 p-3 rounded-lg text-slate-700'
            : 'bg-indigo-600 p-3 rounded-lg text-white self-end ml-auto max-w-[80%]';
        msg.innerText = text;
        chatContent.appendChild(msg);
        chatContent.scrollTop = chatContent.scrollHeight;
    }

    const aiToggle = document.getElementById('ai-toggle');
    const chatPanel = document.getElementById('chat-panel');
    if (aiToggle && chatPanel) {
        aiToggle.onclick = () => {
            chatPanel.style.display = chatPanel.style.display === 'flex' ? 'none' : 'flex';
        };
    }

    const closeChat = document.getElementById('close-chat');
    if (closeChat && chatPanel) {
        closeChat.onclick = () => chatPanel.style.display = 'none';
    }

    const sendChat = document.getElementById('send-chat');
    const chatInput = document.getElementById('chat-input');
    if (sendChat && chatInput) {
        sendChat.onclick = async () => {
            const text = chatInput.value.trim();
            if (!text) return;

            addChatMessage('user', text);
            chatInput.value = '';

            setTimeout(() => {
                if (text.toLowerCase().includes('safe')) {
                    addChatMessage('bot', "Areas like Jubilee Hills and Gachibowli are generally safer, but always check the live heatmap for recent activity.");
                } else if (text.toLowerCase().includes('night')) {
                    addChatMessage('bot', "Night risks increase in less crowded areas. Stick to the main roads of Banjara Hills or Hitech City after 10 PM.");
                } else {
                    addChatMessage('bot', "I'm monitoring Hyderabad safety data. Click any area on the map to get a specific risk assessment.");
                }
            }, 600);
        };

        chatInput.onkeypress = (e) => { if (e.key === 'Enter') sendChat.click(); };
    }

    // ---------------- USER LOCATION ----------------
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(pos => {
            const { latitude, longitude } = pos.coords;

            if (bounds.contains([latitude, longitude])) {
                map.setView([latitude, longitude], 14);

                L.circle([latitude, longitude], {
                    radius: 200,
                    color: '#4f46e5',
                    fillColor: '#4f46e5',
                    fillOpacity: 0.2
                }).addTo(map).bindPopup("You are here").openPopup();

                // 🔹 Fetch real incidents for user location immediately
                fetchLocationInfo(latitude, longitude);
            }
        });
    }

});
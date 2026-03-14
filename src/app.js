/**
 * Sakura Front History - Main Application
 * Visualizes cherry blossom front progression across Japan
 */

// Global state
const state = {
    sakuraData: null,
    map: null,
    markers: {},
    currentYear: 2025,
    currentDate: null,
    isPlaying: false,
    playbackSpeed: 3, // days per second
    animationId: null,
    lastFrameTime: 0,
    petals: [],
    petalsCanvas: null,
    petalsCtx: null
};

// Constants
const START_MONTH = 1;  // January (for Okinawa)
const START_DAY = 1;
const END_MONTH = 5;    // May
const END_DAY = 31;

const MARKER_COLORS = {
    waiting: '#aaaaaa',
    blooming: '#ffb7c5',
    fullBloom: '#ff69b4'
};

/**
 * Initialize the application
 */
async function init() {
    try {
        console.log('Loading sakura data...');
        // Load sakura data
        const response = await fetch('sakura-data.json');
        state.sakuraData = await response.json();
        console.log('Data loaded:', state.sakuraData.stations.length, 'stations');

        // Initialize map
        console.log('Initializing map...');
        initMap();

        // Initialize markers
        console.log('Initializing markers...');
        initMarkers();

        // Initialize controls
        console.log('Initializing controls...');
        initControls();

        // Initialize sakura petals
        console.log('Initializing petals...');
        initPetals();

        // Set initial date
        console.log('Setting initial date...');
        resetDate();

        // Hide loading screen
        console.log('Initialization complete!');
        document.getElementById('loading').style.display = 'none';

    } catch (error) {
        console.error('Failed to initialize:', error);
        document.querySelector('#loading p').textContent = 'データの読み込みに失敗しました';
    }
}

/**
 * Initialize Leaflet map
 */
function initMap() {
    // Create map centered on Japan
    state.map = L.map('map', {
        center: [36.5, 138.0],
        zoom: 5,
        minZoom: 4,
        maxZoom: 10,
        zoomControl: true
    });

    // Use pale tile layer for better visibility
    L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png', {
        attribution: '<a href="https://maps.gsi.go.jp/development/ichiran.html">地理院タイル</a>',
        maxZoom: 18
    }).addTo(state.map);
}

/**
 * Initialize markers for all stations
 */
function initMarkers() {
    state.sakuraData.stations.forEach(station => {
        const marker = L.marker([station.lat, station.lng], {
            icon: L.divIcon({
                className: 'sakura-marker',
                html: `<div class="sakura-circle" data-station="${station.id}"></div>`,
                iconSize: [20, 20],
                iconAnchor: [10, 10]
            })
        });

        marker.bindTooltip(station.name, {
            className: 'station-tooltip',
            direction: 'top',
            offset: [0, -10]
        });

        marker.addTo(state.map);
        state.markers[station.id] = {
            marker: marker,
            element: null, // Will be set after adding to map
            station: station
        };
    });

    // Get DOM references for marker elements
    setTimeout(() => {
        Object.keys(state.markers).forEach(stationId => {
            const element = document.querySelector(`.sakura-circle[data-station="${stationId}"]`);
            if (element) {
                state.markers[stationId].element = element;
            }
        });
    }, 100);
}

/**
 * Initialize control event listeners
 */
function initControls() {
    // Year slider
    const yearSlider = document.getElementById('year-slider');
    const yearDisplay = document.getElementById('year-display');

    yearSlider.addEventListener('input', (e) => {
        state.currentYear = parseInt(e.target.value);
        yearDisplay.textContent = state.currentYear;
        resetDate();
        updateMarkers();
    });

    // Play/pause button
    const playBtn = document.getElementById('play-btn');
    playBtn.addEventListener('click', togglePlayback);

    // Reset button
    const resetBtn = document.getElementById('reset-btn');
    resetBtn.addEventListener('click', () => {
        stopPlayback();
        resetDate();
        updateMarkers();
    });

    // Speed buttons
    const speedBtns = document.querySelectorAll('.speed-btn');
    speedBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            speedBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            state.playbackSpeed = parseInt(btn.dataset.speed);
        });
    });
}

/**
 * Initialize sakura petals canvas
 */
function initPetals() {
    state.petalsCanvas = document.getElementById('petals-canvas');
    if (!state.petalsCanvas) {
        console.error('petals-canvas not found');
        return;
    }
    state.petalsCtx = state.petalsCanvas.getContext('2d');

    // Handle resize
    function resizeCanvas() {
        state.petalsCanvas.width = state.petalsCanvas.offsetWidth;
        state.petalsCanvas.height = state.petalsCanvas.offsetHeight;
    }

    resizeCanvas();
    window.addEventListener('resize', resizeCanvas);
}

/**
 * Reset date to start of season
 */
function resetDate() {
    state.currentDate = new Date(state.currentYear, START_MONTH - 1, START_DAY);
    updateDateDisplay();
}

/**
 * Update the date display
 */
function updateDateDisplay() {
    const dateEl = document.getElementById('current-date');
    const month = state.currentDate.getMonth() + 1;
    const day = state.currentDate.getDate();
    dateEl.textContent = `${month}月${day}日`;
}

/**
 * Toggle playback state
 */
function togglePlayback() {
    if (state.isPlaying) {
        stopPlayback();
    } else {
        startPlayback();
    }
}

/**
 * Start playback
 */
function startPlayback() {
    state.isPlaying = true;
    document.getElementById('play-btn').textContent = '⏸';
    state.lastFrameTime = performance.now();
    animate();
}

/**
 * Stop playback
 */
function stopPlayback() {
    state.isPlaying = false;
    document.getElementById('play-btn').textContent = '▶';
    if (state.animationId) {
        cancelAnimationFrame(state.animationId);
        state.animationId = null;
    }
}

/**
 * Main animation loop
 */
function animate() {
    if (!state.isPlaying) return;

    const now = performance.now();
    const elapsed = now - state.lastFrameTime;

    // Advance date based on speed (days per second)
    if (elapsed >= 1000 / state.playbackSpeed) {
        advanceDate();
        state.lastFrameTime = now;
    }

    // Update petals
    updatePetals();
    drawPetals();

    state.animationId = requestAnimationFrame(animate);
}

/**
 * Advance the current date by one day
 */
function advanceDate() {
    state.currentDate.setDate(state.currentDate.getDate() + 1);

    // Check if we've reached the end of the season
    if (state.currentDate.getMonth() + 1 > END_MONTH ||
        (state.currentDate.getMonth() + 1 === END_MONTH && state.currentDate.getDate() > END_DAY)) {
        stopPlayback();
        return;
    }

    updateDateDisplay();
    updateMarkers();

    // Spawn petals from full bloom stations
    spawnPetalsFromFullBloom();
}

/**
 * Update marker colors based on current date
 */
function updateMarkers() {
    const yearData = state.sakuraData.records[state.currentYear.toString()];
    if (!yearData) return;

    const currentDateStr = formatDate(state.currentDate);

    Object.keys(state.markers).forEach(stationId => {
        const markerData = state.markers[stationId];
        const stationData = yearData[stationId];
        const element = markerData.element;

        if (!element) return;

        // Remove all status classes
        element.classList.remove('blooming', 'full-bloom');

        if (!stationData) {
            // No data for this station this year
            return;
        }

        const status = getBloomStatus(stationData, currentDateStr);

        if (status === 'fullBloom') {
            element.classList.add('full-bloom');
        } else if (status === 'blooming') {
            element.classList.add('blooming');
        }
    });
}

/**
 * Get bloom status for a station
 */
function getBloomStatus(stationData, currentDateStr) {
    const bloomDate = stationData.bloom;
    const fullBloomDate = stationData.fullBloom;

    if (fullBloomDate && compareDates(currentDateStr, fullBloomDate) >= 0) {
        return 'fullBloom';
    }

    if (bloomDate && compareDates(currentDateStr, bloomDate) >= 0) {
        return 'blooming';
    }

    return 'waiting';
}

/**
 * Format date as MM-DD
 */
function formatDate(date) {
    const month = (date.getMonth() + 1).toString().padStart(2, '0');
    const day = date.getDate().toString().padStart(2, '0');
    return `${month}-${day}`;
}

/**
 * Compare two date strings (MM-DD format)
 * Returns negative if a < b, positive if a > b, 0 if equal
 */
function compareDates(a, b) {
    const [aMonth, aDay] = a.split('-').map(Number);
    const [bMonth, bDay] = b.split('-').map(Number);

    if (aMonth !== bMonth) return aMonth - bMonth;
    return aDay - bDay;
}

/**
 * Spawn sakura petals from full bloom stations
 */
function spawnPetalsFromFullBloom() {
    const yearData = state.sakuraData.records[state.currentYear.toString()];
    if (!yearData) return;

    const currentDateStr = formatDate(state.currentDate);

    Object.keys(state.markers).forEach(stationId => {
        const stationData = yearData[stationId];
        if (!stationData) return;

        const status = getBloomStatus(stationData, currentDateStr);

        if (status === 'fullBloom') {
            // Get marker position on screen
            const markerData = state.markers[stationId];
            const latlng = L.latLng(markerData.station.lat, markerData.station.lng);
            const point = state.map.latLngToContainerPoint(latlng);

            // Spawn some petals
            for (let i = 0; i < 2; i++) {
                spawnPetal(point.x, point.y);
            }
        }
    });
}

/**
 * Spawn a single petal at given position
 */
function spawnPetal(x, y) {
    if (state.petals.length > 200) return; // Limit total petals

    state.petals.push({
        x: x + (Math.random() - 0.5) * 30,
        y: y,
        size: 4 + Math.random() * 4,
        rotation: Math.random() * Math.PI * 2,
        rotationSpeed: (Math.random() - 0.5) * 0.1,
        vx: (Math.random() - 0.5) * 2,
        vy: 1 + Math.random() * 2,
        opacity: 0.8 + Math.random() * 0.2,
        sway: Math.random() * Math.PI * 2
    });
}

/**
 * Update petal positions
 */
function updatePetals() {
    state.petals = state.petals.filter(petal => {
        // Update position
        petal.x += petal.vx + Math.sin(petal.sway) * 0.5;
        petal.y += petal.vy;
        petal.rotation += petal.rotationSpeed;
        petal.sway += 0.05;
        petal.opacity -= 0.003;

        // Remove if off screen or faded
        return petal.y < state.petalsCanvas.height + 20 && petal.opacity > 0;
    });
}

/**
 * Draw petals on canvas
 */
function drawPetals() {
    const ctx = state.petalsCtx;
    ctx.clearRect(0, 0, state.petalsCanvas.width, state.petalsCanvas.height);

    state.petals.forEach(petal => {
        ctx.save();
        ctx.translate(petal.x, petal.y);
        ctx.rotate(petal.rotation);
        ctx.globalAlpha = petal.opacity;

        // Draw petal shape
        ctx.fillStyle = '#ffb7c5';
        ctx.beginPath();
        ctx.ellipse(0, 0, petal.size, petal.size * 0.6, 0, 0, Math.PI * 2);
        ctx.fill();

        // Add highlight
        ctx.fillStyle = 'rgba(255, 255, 255, 0.5)';
        ctx.beginPath();
        ctx.ellipse(-petal.size * 0.2, -petal.size * 0.15, petal.size * 0.3, petal.size * 0.2, 0, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();
    });
}

// Start the application
document.addEventListener('DOMContentLoaded', init);

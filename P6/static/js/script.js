// Video element and controls elements
const video = document.getElementById('myVideo');
const playBtn = document.getElementById('playBtn');
const muteBtn = document.getElementById('muteBtn');
const currentTimeText = document.getElementById('currentTime');
const durationText = document.getElementById('duration');
const timeline = document.getElementById('timeline');
const timelineContainer = document.getElementById('timelineContainer');

// Format time in seconds to M:SS format
function formatTime(seconds) {
    if (isNaN(seconds)) return "0:00";
    const min = Math.floor(seconds / 60);
    const sec = Math.floor(seconds % 60);
    return `${min}:${sec < 10 ? '0' : ''}${sec}`;
}

// Update duration when metadata loads
if (video) {
    video.addEventListener('loadedmetadata', () => {
        durationText.innerText = formatTime(video.duration);
    });

    // Fallback if metadata is already loaded
    if (video.readyState >= 1) {
        durationText.innerText = formatTime(video.duration);
    }

    // Update timeline and current time text as video plays
    video.addEventListener('timeupdate', () => {
        if (video.duration) {
            const pct = (video.currentTime / video.duration) * 100;
            timeline.style.width = `${pct}%`;
            currentTimeText.innerText = formatTime(video.currentTime);
        }
    });

    // Reset play button when video ends
    video.addEventListener('ended', () => {
        playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
    });
}

// Seek position on timeline click
if (timelineContainer && video) {
    timelineContainer.addEventListener('click', (e) => {
        const rect = timelineContainer.getBoundingClientRect();
        const clickX = e.clientX - rect.left;
        const width = rect.width;
        if (video.duration) {
            const newTime = (clickX / width) * video.duration;
            video.currentTime = newTime;
        }
    });
}

// Toggle Play / Pause
function togglePlay() {
    if (!video) return;
    if (video.paused) {
        video.play();
        playBtn.innerHTML = '<i class="fa-solid fa-pause"></i>';
    } else {
        video.pause();
        playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
    }
}

// Toggle Mute / Unmute
function toggleMute() {
    if (!video) return;
    if (video.muted) {
        video.muted = false;
        muteBtn.innerHTML = '<i class="fa-solid fa-volume-high"></i>';
    } else {
        video.muted = true;
        muteBtn.innerHTML = '<i class="fa-solid fa-volume-xmark"></i>';
    }
}

// Enter Fullscreen on Video Container
function fullscreenVideo() {
    const container = document.getElementById('videoContainer');
    if (!container) return;
    
    if (container.requestFullscreen) {
        container.requestFullscreen();
    } else if (container.webkitRequestFullscreen) {
        container.webkitRequestFullscreen(); // Safari
    } else if (container.msRequestFullscreen) {
        container.msRequestFullscreen(); // IE11
    }
}

// --- ADVANCED REAL-TIME STREAM DOWNLOAD TRACKER ---
async function startInteractiveDownload() {
    const btn = document.getElementById('startDownloadBtn');
    const progressContainer = document.getElementById('downloadProgressContainer');
    const successMsg = document.getElementById('downloadSuccessMsg');
    const progressFill = document.getElementById('progressFill');
    const progressPct = document.getElementById('progressPct');
    const downloadSpeed = document.getElementById('downloadSpeed');
    const downloadedSize = document.getElementById('downloadedSize');
    const etaTime = document.getElementById('etaTime');

    if (!btn) return;

    // Reset UI states
    btn.disabled = true;
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Menghubungkan...';
    if (successMsg) successMsg.style.display = 'none';
    if (progressContainer) progressContainer.style.display = 'block';
    if (progressFill) progressFill.style.width = '0%';
    if (progressPct) progressPct.innerText = '0%';
    if (downloadSpeed) downloadSpeed.innerText = '0.0 MB/s';
    if (downloadedSize) downloadedSize.innerText = '0.00 MB / 20.94 MB';
    if (etaTime) etaTime.innerText = 'Menghitung...';

    // Download path (from static files)
    const url = '/static/video/bla.mp4';
    
    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

        const reader = response.body.getReader();
        const contentLengthHeader = response.headers.get('Content-Length');
        const totalSize = contentLengthHeader ? parseInt(contentLengthHeader, 10) : 21961261; // 21,961,261 Bytes for bla.mp4
        
        let receivedLength = 0;
        let chunks = [];
        
        let startTime = performance.now();
        let lastLoggedTime = startTime;
        let lastReceivedLength = 0;

        while(true) {
            const {done, value} = await reader.read();
            
            if (done) {
                break;
            }

            chunks.push(value);
            receivedLength += value.length;

            const currentTime = performance.now();
            const elapsedSinceStart = (currentTime - startTime) / 1000; // in seconds
            const intervalElapsed = (currentTime - lastLoggedTime) / 1000; // time since last UI update

            // Throttle UI updates to once every ~100ms or when done
            if (intervalElapsed >= 0.1 || receivedLength === totalSize) {
                // Calculate instant speed for the interval
                const bytesInInterval = receivedLength - lastReceivedLength;
                const speedBps = bytesInInterval / intervalElapsed;
                const speedMbps = speedBps / (1024 * 1024);
                
                if (downloadSpeed) {
                    downloadSpeed.innerText = `${speedMbps.toFixed(2)} MB/s`;
                }

                // Calculate progress percentage
                const pct = (receivedLength / totalSize) * 100;
                if (progressFill) progressFill.style.width = `${pct.toFixed(1)}%`;
                if (progressPct) progressPct.innerText = `${pct.toFixed(0)}%`;

                // Display exact size downloaded in MB
                const currentMB = receivedLength / (1024 * 1024);
                const totalMB = totalSize / (1024 * 1024);
                if (downloadedSize) {
                    downloadedSize.innerText = `${currentMB.toFixed(2)} MB / ${totalMB.toFixed(2)} MB`;
                }

                // Calculate ETA (Estimated Time of Arrival) based on instant speed
                if (speedBps > 50000) { // Only estimate if speed is reasonable to avoid division issues
                    const remainingBytes = totalSize - receivedLength;
                    const etaSeconds = remainingBytes / speedBps;
                    if (etaTime) {
                        etaTime.innerText = etaSeconds > 0 ? `${etaSeconds.toFixed(1)} detik` : 'Selesai';
                    }
                } else {
                    if (etaTime) etaTime.innerText = 'Menghitung...';
                }

                lastLoggedTime = currentTime;
                lastReceivedLength = receivedLength;
            }
        }

        // Combine all chunks into one Single Blob
        const blob = new Blob(chunks, { type: 'video/mp4' });
        const blobUrl = URL.createObjectURL(blob);
        
        // Programmatically trigger download dialog in browser
        const a = document.createElement('a');
        a.href = blobUrl;
        a.download = 'video_motivasi.mp4';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        
        // Revoke the object URL to free memory after a delay
        setTimeout(() => URL.revokeObjectURL(blobUrl), 100);

        // Success Alert Feedback
        if (successMsg) successMsg.style.display = 'flex';
        btn.disabled = false;
        btn.innerHTML = '<i class="fa-solid fa-circle-check"></i> Unduh Selesai!';
        
    } catch (error) {
        console.error('Interactive download failed:', error);
        alert('Gagal mengunduh file secara interaktif. Mencoba download standar...');
        directDownload();
        
        btn.disabled = false;
        btn.innerHTML = '<i class="fa-solid fa-down-to-bracket"></i> Mulai Download Interaktif';
    }
}

// Fallback standard direct download
function directDownload() {
    window.location.href = '/download';
}

let slowFactor = 2; // default

function setSlow(x) {
    slowFactor = x;
    document.getElementById("status").textContent = "Selected: " + x + "× slow-mo";
}

async function uploadVideo() {
    const fileInput = document.getElementById("videoInput");
    const progressBox = document.getElementById("progressBox");
    const progressFill = document.getElementById("progressFill");
    const progressText = document.getElementById("progressText");
    const status = document.getElementById("status");

    if (!fileInput.files.length) {
        status.textContent = "Please select a video!";
        status.style.color = "#f87171";
        return;
    }

    let file = fileInput.files[0];

    // Prepare upload
    let formData = new FormData();
    formData.append("file", file);
    formData.append("slow_factor", slowFactor);

    progressBox.style.display = "block";
    progressFill.style.width = "10%";
    progressText.textContent = "Starting...";

    try {
        let response = await fetch("/slowmo", {
            method: "POST",
            body: formData
        });

        let data = await response.json();
        progressFill.style.width = "100%";
        progressText.textContent = "Done";

        status.textContent = "Processing complete! Downloading...";
        status.style.color = "#22c55e";

        // Download
        if (data.download_url) {
            let a = document.createElement("a");
            a.href = data.download_url;
            a.download = "slowmo_output.mp4";
            a.click();
        }

    } catch (e) {
        status.textContent = "Error: " + e.toString();
        status.style.color = "#f87171";
        console.error(e);
    }
}

document.getElementById("videoInput").addEventListener("change", (e) => {
    let f = e.target.files[0];
    document.getElementById("fileName").textContent = f ? f.name : "No file selected";
});


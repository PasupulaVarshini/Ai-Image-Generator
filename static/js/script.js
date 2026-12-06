
async function generateImage() {

    const prompt = document.getElementById("prompt").value.trim();
    const button = document.getElementById("generateBtn");
    const status = document.getElementById("status");
    const imageContainer = document.getElementById("imageContainer");
    const downloadBtn = document.getElementById("downloadBtn");

    if (!prompt) {
        status.textContent = "Please enter an image description!";
        return;
    }

    button.disabled = true;
    button.textContent = "Generating...";
    status.textContent = "AI is creating your image. Please wait...";
    imageContainer.innerHTML = "<p>Generating your image...</p>";
    downloadBtn.style.display = "none";

    try {

        const response = await fetch("/generate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ prompt: prompt })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "Image generation failed.");
        }

        const imageURL = "data:image/png;base64," + data.image;

        const img = document.createElement("img");
        img.src = imageURL;
        img.alt = "AI Generated Image";

        imageContainer.innerHTML = "";
        imageContainer.appendChild(img);

        downloadBtn.href = imageURL;
        downloadBtn.style.display = "inline-block";

        status.textContent = "Image generated successfully!";

    } catch (error) {

        imageContainer.innerHTML = "<p>Image could not be generated.</p>";
        status.textContent = error.message;

    } finally {

        button.disabled = false;
        button.textContent = "Generate Image";

    }
}

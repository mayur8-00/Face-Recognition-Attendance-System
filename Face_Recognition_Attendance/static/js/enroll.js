(() => {
  const video = document.getElementById("video"),
    canvas = document.getElementById("canvas"),
    start = document.getElementById("start"),
    capture = document.getElementById("capture"),
    submit = document.getElementById("submit"),
    status = document.getElementById("status"),
    count = document.getElementById("sampleCount"),
    ctx = canvas.getContext("2d");
  let stream = null,
    images = [];
  const csrf = () =>
    document.cookie
      .split("; ")
      .find((x) => x.startsWith("csrftoken="))
      ?.split("=")[1] || "";
  start.onclick = async () => {
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "user" },
        audio: false,
      });
      video.srcObject = stream;
      await video.play();
      capture.disabled = false;
      status.textContent =
        "Camera ready. Capture 5–10 samples with small angle changes.";
    } catch (e) {
      status.textContent = "Camera error: " + e.message;
    }
  };
  capture.onclick = () => {
    if (!video.videoWidth) return;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);
    images.push(canvas.toDataURL("image/jpeg", 0.85));
    count.textContent = images.length;
    submit.disabled = images.length < 3;
    status.textContent =
      "Captured sample " +
      images.length +
      ". Move slightly and capture another.";
    if (images.length >= 20) capture.disabled = true;
  };
  submit.onclick = async () => {
    submit.disabled = true;
    status.textContent = "Saving samples and training model...";
    try {
      const r = await fetch(window.ENROLL_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() },
        body: JSON.stringify({ images }),
      });
      const d = await r.json();
      if (!r.ok || !d.ok) throw Error(d.error || "Enrollment failed");
      status.textContent = `Success! Saved ${d.saved} samples. Model trained with ${d.training_samples} samples.`;
      capture.disabled = true;
    } catch (e) {
      status.textContent = e.message;
      submit.disabled = images.length < 3;
    }
  };
  window.addEventListener("beforeunload", () => {
    if (stream) stream.getTracks().forEach((t) => t.stop());
  });
})();

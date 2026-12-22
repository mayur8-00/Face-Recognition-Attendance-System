(() => {
  const video = document.getElementById("video"),
    canvas = document.getElementById("overlay"),
    ctx = canvas.getContext("2d"),
    start = document.getElementById("start"),
    stop = document.getElementById("stop"),
    status = document.getElementById("status"),
    results = document.getElementById("results"),
    count = document.getElementById("faceCount");
  let stream = null,
    timer = null,
    busy = false;
  const csrf = () =>
    document.cookie
      .split("; ")
      .find((x) => x.startsWith("csrftoken="))
      ?.split("=")[1] || "";
  const esc = (s) =>
    String(s).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  async function process() {
    if (busy || !stream || video.readyState < 2) return;
    busy = true;
    try {
      const c = document.createElement("canvas");
      c.width = video.videoWidth;
      c.height = video.videoHeight;
      c.getContext("2d").drawImage(video, 0, 0);
      const r = await fetch(window.DETECT_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() },
        body: JSON.stringify({ image: c.toDataURL("image/jpeg", 0.75) }),
      });
      const d = await r.json();
      if (!r.ok || !d.ok) throw Error(d.error || "Detection failed");
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      d.faces.forEach((f) => {
        ctx.strokeStyle = f.recognized ? "#22c55e" : "#f59e0b";
        ctx.lineWidth = 3;
        ctx.strokeRect(f.x, f.y, f.w, f.h);
        ctx.fillStyle = ctx.strokeStyle;
        ctx.font = "16px Arial";
        ctx.fillText(f.name, f.x, Math.max(20, f.y - 8));
      });
      count.textContent = d.count;
      results.innerHTML = d.faces.length
        ? d.faces
            .map(
              (f) =>
                `<div class="result-item"><strong>${esc(f.name)}</strong><small>${esc(f.employee_id || "Not recognized")} · ${esc(f.attendance || "No attendance")}</small></div>`,
            )
            .join("")
        : '<p class="muted">No faces detected.</p>';
      status.textContent =
        "Recognition running · " + new Date().toLocaleTimeString();
    } catch (e) {
      status.textContent = e.message;
    } finally {
      busy = false;
    }
  }
  start.onclick = async () => {
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "user" },
        audio: false,
      });
      video.srcObject = stream;
      await video.play();
      start.disabled = true;
      stop.disabled = false;
      timer = setInterval(process, 1200);
    } catch (e) {
      status.textContent = "Camera error: " + e.message;
    }
  };
  stop.onclick = () => {
    clearInterval(timer);
    if (stream) stream.getTracks().forEach((t) => t.stop());
    stream = null;
    video.srcObject = null;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    start.disabled = false;
    stop.disabled = true;
    status.textContent = "Camera stopped.";
  };
  window.addEventListener("beforeunload", () => {
    if (stream) stream.getTracks().forEach((t) => t.stop());
  });
})();

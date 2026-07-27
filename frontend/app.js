const form = document.querySelector("#convert-form");
const status = document.querySelector("#status");
const result = document.querySelector("#result");
const tempoMode = form.elements.tempo_mode;
const bpmField = document.querySelector("#bpm-field");
const fileInput = form.elements.midi_file;

tempoMode.addEventListener("change", () => {
  bpmField.hidden = tempoMode.value !== "manual";
});
fileInput.addEventListener("change", () => {
  document.querySelector("#file-label").textContent = fileInput.files[0]?.name || "Choose a MIDI file";
});
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = form.querySelector("button");
  button.disabled = true;
  status.classList.remove("error");
  status.textContent = "Reading the performance and engraving your score…";
  result.hidden = true;
  try {
    const response = await fetch("/api/convert", {
      method: "POST",
      body: new FormData(form),
    });
    const contentType = response.headers.get("content-type") || "";
    const payload = contentType.includes("application/json")
      ? await response.json()
      : { detail: await response.text() };
    if (!response.ok) throw new Error(payload.detail || "Conversion failed.");
    document.querySelector("#xml-download").href = payload.musicxml_url;
    document.querySelector("#pdf-download").href = payload.pdf_url;
    const osmd = new opensheetmusicdisplay.OpenSheetMusicDisplay("score", {
      autoResize: true, drawTitle: true, backend: "svg",
    });
    await osmd.load(payload.musicxml_url);
    osmd.render();
    status.textContent = `${payload.tempo_bpm} BPM · ${payload.time_signature}`;
    result.hidden = false;
    result.scrollIntoView({ behavior: "smooth" });
  } catch (error) {
    status.textContent = error instanceof TypeError
      ? "The converter could not be reached. Check your Tailscale connection and try again."
      : error.message;
    status.classList.add("error");
  } finally {
    button.disabled = false;
  }
});

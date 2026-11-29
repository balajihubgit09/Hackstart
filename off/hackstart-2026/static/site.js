const dialog = document.querySelector("#registration");
const form = document.querySelector("#signup");
const title = document.querySelector("#dialog-title");
const feedback = form.querySelector(".feedback");
const submit = form.querySelector(".submit");
const success = dialog.querySelector(".success");

document.querySelectorAll("[data-register]").forEach(button => {
  button.addEventListener("click", () => {
    if (submit.disabled) {
      dialog.showModal();
      return;
    }
    success.hidden = true;
    form.hidden = false;
    feedback.hidden = true;
    title.textContent = "Register for free.";
    if (button.dataset.track) form.elements.track.value = button.dataset.track;
    dialog.showModal();
    form.elements.name.focus();
  });
});
dialog.querySelector(".close").addEventListener("click", () => dialog.close());
dialog.querySelector(".done").addEventListener("click", () => dialog.close());
dialog.addEventListener("click", event => {
  if (event.target !== dialog) return;
  const box = dialog.getBoundingClientRect();
  if (event.clientX < box.left || event.clientX > box.right ||
      event.clientY < box.top || event.clientY > box.bottom) dialog.close();
});

form.addEventListener("submit", async event => {
  event.preventDefault();
  if (submit.disabled) return;
  const data = new FormData(form);
  submit.disabled = true;
  submit.textContent = "Submitting…";
  feedback.hidden = true;
  try {
    const response = await fetch(form.action, { method: "POST", body: data });
    const result = await response.json();
    if (!response.ok) throw new Error(result.message);
    document.querySelector("#selected-track").textContent = data.get("track");
    title.textContent = "You’re registered!";
    form.hidden = true;
    success.hidden = false;
    form.reset();
    if (dialog.open) dialog.querySelector(".done").focus();
  } catch (error) {
    feedback.textContent = error instanceof TypeError || error instanceof SyntaxError
      ? "We couldn’t confirm your registration. Check your connection and try again."
      : error.message;
    feedback.hidden = false;
  } finally {
    submit.disabled = false;
    submit.textContent = "Submit registration";
  }
});

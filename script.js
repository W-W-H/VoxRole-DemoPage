(() => {
  "use strict";

  const copyText = async (text) => {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    const copied = document.execCommand("copy");
    area.remove();
    if (!copied) throw new Error("Copy command failed");
  };

  document.addEventListener("click", async (event) => {
    const button = event.target.closest(".copy-prompt");
    if (!button) return;
    event.preventDefault();
    event.stopPropagation();

    const target = document.getElementById(button.dataset.copyTarget);
    if (!target) return;

    const status = button.querySelector(".copy-status");
    try {
      await copyText(target.innerText);
      button.classList.add("copied");
      if (status) status.textContent = "Copied";
      window.setTimeout(() => {
        button.classList.remove("copied");
        if (status) status.textContent = "";
      }, 1600);
    } catch (error) {
      if (status) status.textContent = "Failed";
      window.setTimeout(() => { if (status) status.textContent = ""; }, 1800);
    }
  });
})();

{
    const dialog = document.querySelector("#screenshot-viewer");

    if (typeof dialog?.showModal === "function") {
        const links = [...document.querySelectorAll(".gallery a[data-screenshot-position]")];
        const image = dialog.querySelector("img");
        const caption = dialog.querySelector("[data-caption]");
        const position = dialog.querySelector("[data-position]");
        const original = dialog.querySelector("[data-original]");
        const previous = dialog.querySelector("[data-previous]");
        const next = dialog.querySelector("[data-next]");
        let opener;
        let currentIndex;
        let pointerStartedOnBackdrop = false;
        let swipeStart;

        function showImage(index) {
            if (index < 0 || index >= links.length) {
                return;
            }

            currentIndex = index;
            const link = links[index];
            const title = link.querySelector("img").alt;
            image.alt = title;
            image.src = link.href;
            original.href = link.href;
            caption.textContent = title;

            if (position) {
                position.textContent = link.dataset.screenshotPosition;
                previous.setAttribute("aria-disabled", index === 0);
                next.setAttribute("aria-disabled", index === links.length - 1);
            }
        }

        links.forEach((link, index) => {
            link.addEventListener("click", (event) => {
                if (event.defaultPrevented || event.button !== 0 ||
                    event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) {
                    return;
                }

                opener = link;
                pointerStartedOnBackdrop = false;
                showImage(index);
                dialog.hidden = false;
                dialog.showModal();
                dialog.scrollTop = 0;
                event.preventDefault();
            });
        });

        dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
        previous?.addEventListener("click", () => showImage(currentIndex - 1));
        next?.addEventListener("click", () => showImage(currentIndex + 1));
        dialog.addEventListener("keydown", (event) => {
            if (!position || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) {
                return;
            }
            if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
                event.preventDefault();
                showImage(currentIndex + (event.key === "ArrowLeft" ? -1 : 1));
            }
        });
        dialog.addEventListener("pointerdown", (event) => {
            pointerStartedOnBackdrop = event.target === dialog;
            if (event.pointerType === "touch") {
                swipeStart = position && event.isPrimary && event.target === image
                    ? { id: event.pointerId, x: event.clientX, y: event.clientY }
                    : null;
            }
        });
        dialog.addEventListener("pointerup", (event) => {
            if (swipeStart?.id !== event.pointerId) {
                return;
            }

            const dx = event.clientX - swipeStart.x;
            const dy = event.clientY - swipeStart.y;
            swipeStart = null;
            if (Math.abs(dx) >= 48 && Math.abs(dx) > 1.5 * Math.abs(dy)) {
                showImage(currentIndex + (dx < 0 ? 1 : -1));
            }
        });
        dialog.addEventListener("pointercancel", () => {
            swipeStart = null;
        });
        dialog.addEventListener("click", (event) => {
            if (pointerStartedOnBackdrop && event.target === dialog) {
                dialog.close();
            }
        });
        dialog.addEventListener("close", () => {
            swipeStart = null;
            opener.focus();
        });
    }
}

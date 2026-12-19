document.addEventListener("DOMContentLoaded", function () {
    const sidebar = document.getElementById("primary-sidebar");
    const toggle = document.getElementById("sidebarToggle");

    if (toggle && sidebar) {
        toggle.addEventListener("click", function () {
            const open = sidebar.classList.toggle("open");
            toggle.setAttribute("aria-expanded", open ? "true" : "false");
        });
    }

    const pinToggle = document.getElementById("sidebarPinToggle");
    if (pinToggle && sidebar) {
        const storageKey = "kaelp-sidebar-pinned";
        const pinned = window.localStorage.getItem(storageKey) === "true";

        function setPinned(isPinned) {
            document.body.classList.toggle("sidebar-pinned", isPinned);
            sidebar.classList.toggle("is-pinned", isPinned);
            pinToggle.setAttribute("aria-pressed", isPinned ? "true" : "false");
            pinToggle.setAttribute("aria-label", isPinned ? "Unpin sidebar" : "Pin sidebar");
            pinToggle.title = isPinned ? "Unpin sidebar" : "Pin sidebar";
            pinToggle.querySelector(".sidebar-pin-label").textContent =
                isPinned ? "Unpin sidebar" : "Pin sidebar";
            window.localStorage.setItem(storageKey, isPinned ? "true" : "false");
        }

        setPinned(pinned);
        pinToggle.addEventListener("click", function (event) {
            const shouldPin = !sidebar.classList.contains("is-pinned");
            setPinned(shouldPin);
            if (!shouldPin && event.detail > 0) {
                pinToggle.blur();
            }
        });
    }

    const passwordToggle = document.getElementById("passwordToggle");
    const passwordInput = document.getElementById("password");
    if (passwordToggle && passwordInput) {
        passwordToggle.addEventListener("click", function () {
            const reveal = passwordInput.type === "password";
            passwordInput.type = reveal ? "text" : "password";
            passwordToggle.setAttribute("aria-label", reveal ? "Hide password" : "Show password");
            passwordToggle.innerHTML = reveal ? '<i class="bi bi-eye-slash"></i>' : '<i class="bi bi-eye"></i>';
        });
    }

    function updateConnectionStatus() {
        const status = document.getElementById("syncStatus");
        if (!status) return;
        const label = status.querySelector("span");
        if (navigator.onLine) {
            status.innerHTML = '<i class="bi bi-cloud-check"></i><span>Synced</span>';
        } else {
            status.innerHTML = '<i class="bi bi-cloud-slash"></i><span>Offline</span>';
        }
    }

    window.addEventListener("online", updateConnectionStatus);
    window.addEventListener("offline", updateConnectionStatus);
    updateConnectionStatus();
});

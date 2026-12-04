
document.addEventListener("DOMContentLoaded", function () {
    // Automatically hide notification messages.
    const messages = document.querySelectorAll(".message");

    messages.forEach(function (message) {
        setTimeout(function () {
            message.style.transition = "opacity 0.4s";
            message.style.opacity = "0";

            setTimeout(function () {
                message.remove();
            }, 450);
        }, 4000);
    });

    // Confirm before submitting destructive actions.
    const cancelForms = document.querySelectorAll(
        'form[action*="toggle"]'
    );

    cancelForms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const button = event.submitter;

            if (
                button &&
                button.classList.contains("btn-danger")
            ) {
                const confirmed = window.confirm(
                    "Are you sure you want to cancel this meal?"
                );

                if (!confirmed) {
                    event.preventDefault();
                }
            }
        });
    });
});

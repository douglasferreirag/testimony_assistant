
// ==========================================================
// PLANEJAMENTO ANUAL
// ==========================================================

document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById(
        "planner-annual-hours-form"
    );


    // ======================================================
    // GERAR PLANEJAMENTO
    // ======================================================

    const generateButton = document.querySelector(
        '[data-action="generate-planning"]'
    );

    if (generateButton) {

        generateButton.addEventListener("click", function (event) {

            event.preventDefault();

            if (!form) {

                console.error(
                    "Annual planning form not found."
                );

                return;

            }

            if (form.reportValidity()) {
                form.requestSubmit();
            }

        });

    }


    // ======================================================
    // LIMPAR PLANEJAMENTO
    // ======================================================

    const clearButton = document.querySelector(
        '[data-action="clear-planning"]'
    );

    if (clearButton) {

        clearButton.addEventListener("click", function (event) {

            event.preventDefault();

            const confirmation = window.confirm(
                "Deseja realmente limpar o planejamento anual?"
            );

            if (!confirmation) {
                return;
            }

            window.location.href = clearButton.dataset.url;

        });

    }

});

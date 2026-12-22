
// ==========================================================
// PLANEJAMENTO MENSAL DE HORAS
// ==========================================================

document.addEventListener("DOMContentLoaded", function () {


    // ======================================================
    // ELEMENTOS
    // ======================================================

    const form = document.getElementById(
        "planner-monthly-hours-form"
    );

    const generateButton = document.querySelector(
        '[data-action="generate-strategy"]'
    );

    const clearButton = document.querySelector(
        '[data-action="clear-planning"]'
    );


    // ======================================================
    // GERAR ESTRATÉGIA
    // ======================================================

    if (generateButton) {

        generateButton.addEventListener("click", function () {

            if (!form) {

                console.error(
                    "Formulário de planejamento mensal não encontrado!"
                );

                return;

            }

            // Verificar campos obrigatórios
            if (!form.reportValidity()) {
                return;
            }

            // Enviar formulário
            form.requestSubmit();

        });

    }


    // ======================================================
    // LIMPAR PLANEJAMENTO
    // ======================================================

    if (clearButton) {

        clearButton.addEventListener("click", function () {

            const confirmation = window.confirm(
                "Deseja limpar o planejamento e começar novamente?"
            );

            if (!confirmation) {
                return;
            }

            // Retornar à página do planejamento mensal
            window.location.href = clearButton.dataset.url;

        });

    }

});

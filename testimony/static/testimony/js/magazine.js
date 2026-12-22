
// ==========================================================
// FORMULÁRIO DE CADASTRO DE REVISTAS
// ==========================================================

document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("magazine-form");


    // ------------------------------------------------------
    // CADASTRAR
    // ------------------------------------------------------

    const registerButton = document.querySelector(
        '[data-action="register"]'
    );

    if (registerButton) {

        registerButton.addEventListener("click", function (event) {

            event.preventDefault();

            if (form) {
                form.requestSubmit();
            }

        });

    }


    // ------------------------------------------------------
    // LIMPAR
    // ------------------------------------------------------

    const clearButton = document.querySelector(
        '[data-action="clear"]'
    );

    if (clearButton) {

        clearButton.addEventListener("click", function (event) {

            event.preventDefault();

            if (form) {
                form.reset();
            }

        });

    }

});


// ==========================================================
// FORMULÁRIO DE RELATÓRIO MENSAL
// ==========================================================

document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("monthly-report-form");

    const navigation = document.getElementById(
        "monthly-report-navigation"
    );


    // ======================================================
    // CADASTRAR
    // ======================================================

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


    // ======================================================
    // LIMPAR
    // ======================================================

    const clearButton = document.querySelector(
        '[data-action="clear"]'
    );

    if (clearButton) {

        clearButton.addEventListener("click", function (event) {

            event.preventDefault();

            if (!form) return;

            // Resetar formulário
            form.reset();


            // Restaurar data atual
            const dateField = document.getElementById("date");

            if (dateField && navigation) {

                dateField.value = navigation.dataset.currentDate;

            }


            // Limpar horas
            const hoursField = document.getElementById("hours");

            if (hoursField) {
                hoursField.value = "";
            }


            // Limpar minutos
            const minutesField = document.getElementById("minutes");

            if (minutesField) {
                minutesField.value = "";
            }


            // Limpar estudos bíblicos
            const studiesField = document.getElementById("studies");

            if (studiesField) {
                studiesField.value = "";
            }


            // Resetar participação
            const participationField = document.getElementById("participated");

            if (participationField) {
                participationField.value = "";
            }

        });

    }

});

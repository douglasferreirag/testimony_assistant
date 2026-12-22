document.addEventListener("DOMContentLoaded", function () {

    // ======================================================
    // RECUPERAÇÃO DOS DADOS
    // ======================================================

    const historyElement = document.getElementById("monthly-history-data");

    if (!historyElement || typeof Chart === "undefined") {
        console.error(
            "Não foi possível carregar os dados ou a biblioteca dos gráficos."
        );
        return;
    }

    let monthlyHistory = [];

    try {

        monthlyHistory = JSON.parse(historyElement.textContent);

    } catch (error) {

        console.error("Erro ao interpretar o histórico mensal:", error);
        return;

    }

    if (!Array.isArray(monthlyHistory) || monthlyHistory.length === 0) {
        return;
    }


    // ======================================================
    // PREPARAÇÃO DOS DADOS
    // ======================================================

    const labels = monthlyHistory.map(item => item.month || "");

    /*
     * Trabalhamos com minutos para preservar a precisão.
     *
     * Exemplo:
     * 51:17 = 3077 minutos.
     */

    const hoursInMinutes = monthlyHistory.map(item => {

        const value = Number(item.hours_minutes);

        return Number.isFinite(value) ? value : 0;

    });

    const studies = monthlyHistory.map(item => {

        const value = Number(item.studies);

        return Number.isFinite(value) ? value : 0;

    });


    // ======================================================
    // FORMATAÇÃO DE HORAS
    // ======================================================

    function formatMinutes(totalMinutes) {

        const safeMinutes = Math.max(
            0,
            Math.round(totalMinutes || 0)
        );

        const hours = Math.floor(safeMinutes / 60);

        const minutes = safeMinutes % 60;

        return String(hours).padStart(2, "0") + ":" +
               String(minutes).padStart(2, "0");

    }


    // ======================================================
    // CONFIGURAÇÕES GERAIS
    // ======================================================

    Chart.defaults.font.family = "inherit";

    Chart.defaults.color = "#8a929b";

    const commonOptions = {

        responsive: true,

        maintainAspectRatio: false,

        interaction: {
            intersect: false,
            mode: "index"
        },

        plugins: {

            legend: {
                display: false
            },

            tooltip: {

                backgroundColor: "#212529",

                padding: 12,

                cornerRadius: 8,

                titleFont: {
                    weight: "bold"
                }

            }

        }

    };


    // ======================================================
    // GRÁFICO DE EVOLUÇÃO DAS HORAS
    // ======================================================

    const hoursCanvas = document.getElementById("monthlyHoursChart");

    if (hoursCanvas) {

        new Chart(hoursCanvas, {

            type: "line",

            data: {

                labels: labels,

                datasets: [{

                    label: "Horas realizadas",

                    data: hoursInMinutes,

                    borderColor: "#0d6efd",

                    backgroundColor: "rgba(13, 110, 253, 0.10)",

                    borderWidth: 3,

                    pointRadius: 4,

                    pointHoverRadius: 7,

                    pointBackgroundColor: "#ffffff",

                    pointBorderColor: "#0d6efd",

                    pointBorderWidth: 2,

                    fill: true,

                    tension: 0.35

                }]

            },

            options: {

                ...commonOptions,

                plugins: {

                    ...commonOptions.plugins,

                    tooltip: {

                        ...commonOptions.plugins.tooltip,

                        callbacks: {

                            label: function (context) {

                                return " Horas realizadas: " +
                                       formatMinutes(context.parsed.y);

                            }

                        }

                    }

                },

                scales: {

                    x: {

                        grid: {
                            display: false
                        },

                        ticks: {
                            maxRotation: 0
                        }

                    },

                    y: {

                        beginAtZero: true,

                        title: {

                            display: true,

                            text: "Horas realizadas"

                        },

                        ticks: {

                            callback: function (value) {

                                return formatMinutes(value);

                            }

                        },

                        grid: {

                            color: "rgba(0, 0, 0, 0.05)"

                        }

                    }

                }

            }

        });

    }


    // ======================================================
    // GRÁFICO DE ESTUDOS BÍBLICOS
    // ======================================================

    const studiesCanvas = document.getElementById("monthlyStudiesChart");

    if (studiesCanvas) {

        new Chart(studiesCanvas, {

            type: "bar",

            data: {

                labels: labels,

                datasets: [{

                    label: "Estudos bíblicos",

                    data: studies,

                    backgroundColor: "rgba(25, 135, 84, 0.75)",

                    hoverBackgroundColor: "#198754",

                    borderRadius: 7,

                    maxBarThickness: 38

                }]

            },

            options: {

                ...commonOptions,

                plugins: {

                    ...commonOptions.plugins,

                    tooltip: {

                        ...commonOptions.plugins.tooltip,

                        callbacks: {

                            label: function (context) {

                                return " Estudos bíblicos: " +
                                       context.parsed.y;

                            }

                        }

                    }

                },

                scales: {

                    x: {

                        grid: {
                            display: false
                        },

                        ticks: {
                            maxRotation: 0
                        }

                    },

                    y: {

                        beginAtZero: true,

                        ticks: {

                            precision: 0,

                            stepSize: 1

                        },

                        title: {

                            display: true,

                            text: "Quantidade de estudos"

                        },

                        grid: {

                            color: "rgba(0, 0, 0, 0.05)"

                        }

                    }

                }

            }

        });

    }

});
// Revenue Chart

new Chart(
    document.getElementById("paymentChart"),
    {
        type: "bar",

        data: {

            labels: paymentLabels,

            datasets: [{

                label: "Revenue",

                data: paymentValues,

                backgroundColor: [
                    "#0d6efd",
                    "#20c997",
                    "#ffc107",
                    "#dc3545"
                ]

            }]

        },

        options: {

            responsive: true,

            plugins: {

                legend: {

                    display: false

                }

            }

        }

    }
);


// Contract Chart

new Chart(
    document.getElementById("contractChart"),
    {
        type: "pie",

        data: {

            labels: contractLabels,

            datasets: [{

                data: contractValues,

                backgroundColor: [
                    "#0d6efd",
                    "#20c997",
                    "#ffc107"
                ]

            }]

        },

        options: {

            responsive: true

        }

    }
);
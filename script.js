// SAMPLE WATER CONSUMPTION DATA
const weeklyUsage = [180, 220, 160, 250, 200, 150, 190];

// CREATE WATER USAGE CHART
const ctx = document.getElementById("waterChart");

new Chart(ctx, {
    type: "bar",
    data: {
        labels: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        datasets: [{
            label: "Water Usage (Litres)",
            data: weeklyUsage,
            backgroundColor: "#36A9E1",
            borderRadius: 7,
            borderSkipped: false
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                display: false
            }
        },
        scales: {
            y: {
                beginAtZero: true,
                title: {
                    display: true,
                    text: "Litres"
                }
            }
        }
    }
});

// DEMO LEAK DETECTION
const averageUsage = 100;

function checkUsage() {
    const input = document.getElementById("usageInput");
    const usage = Number(input.value);

    const result = document.getElementById("analysisResult");
    const status = document.getElementById("leakStatus");
    const description = document.getElementById("leakDescription");
    const alertBox = document.getElementById("alertBox");
    const today = document.getElementById("todayUsage");

    if (input.value.trim() === "" || !Number.isFinite(usage) || usage < 0) {
        result.innerHTML = "Please enter a valid non-negative water usage value.";
        return;
    }

    today.innerText = usage + " L";

    if (usage > averageUsage * 1.5) {

        status.innerText = "Warning";
        status.style.color = "#d97706";

        description.innerText = "Unusual usage detected";

        result.innerHTML =
            "⚠️ High water consumption detected!<br>" +
            "Current usage: " + usage + " L<br>" +
            "Reference usage: " + averageUsage + " L<br>" +
            "Please inspect taps and pipes for possible leaks.";

        alertBox.className = "alert-box warning-alert";

        alertBox.innerHTML = `
            <span>⚠️</span>
            <div>
                <h3>Unusual Water Usage Detected!</h3>
                <p>Water consumption is above the demo threshold.
                Please check for possible leaks.</p>
            </div>
        `;

    } else {

        status.innerText = "Normal";
        status.style.color = "#159c65";

        description.innerText = "No unusual usage";

        result.innerHTML =
            "✅ Water usage is within the expected demo range.<br>" +
            "Current usage: " + usage + " L";

        alertBox.className = "alert-box normal-alert";

        alertBox.innerHTML = `
            <span>✅</span>
            <div>
                <h3>System Status: Normal</h3>
                <p>No unusual water usage detected in this test.</p>
            </div>
        `;
    }
}

// WELCOME MESSAGE
console.log("Welcome to AquaSave!");
console.log("Smart Water Management System Started.");
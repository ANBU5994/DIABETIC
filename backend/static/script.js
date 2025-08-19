document.getElementById('diabetesForm').onsubmit = async function(e) {
    e.preventDefault();
    const formData = Object.fromEntries(new FormData(e.target));
    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(formData)
        });
        if (!response.ok) {
            throw new Error('Network response was not ok: ' + response.status);
        }
        const result = await response.json();
        let extraMsg = '';
        if (result.DiabeticStatus === 'Hyperglycemic') {
            extraMsg = `<p style='color:red;'><strong>Appointment with doctor is recommended.</strong></p><p style='color:green;'><strong>Scheme allocation is processed within it.</strong></p>`;
        }
        document.getElementById('result').innerHTML = `
            <p><strong>Predicted Glucose Level:</strong> ${result.PredictedGlucose}</p>
            <p><strong>Diabetic Status:</strong> ${result.DiabeticStatus}</p>
            <p><strong>Health Scheme:</strong> ${result.HealthScheme}</p>
            ${extraMsg}
        `;
    } catch (error) {
        document.getElementById('result').innerHTML = `<p style='color:red;'>Error: ${error.message}</p>`;
        console.error('Predict error:', error);
    }
};

async function loadPatients() {
    const response = await fetch('/patients');
    const patients = await response.json();
    if (patients.length === 0) {
        document.getElementById('records').innerHTML = '<p>No records found.</p>';
        return;
    }
    let table = '<div class="table-container"><table><tr>';
    for (let key in patients[0]) {
        table += `<th>${key}</th>`;
    }
    table += '</tr>';
    for (let patient of patients) {
        table += '<tr>';
        for (let key in patient) {
            table += `<td>${patient[key]}</td>`;
        }
        table += '</tr>';
    }
    table += '</table></div>';
    document.getElementById('records').innerHTML = table;
}

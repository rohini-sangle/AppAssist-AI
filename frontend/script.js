async function submitTicket() {

    const description = document
        .getElementById("ticketInput")
        .value
        .trim();

    const result = document.getElementById("result");

    if (!description) {

        result.innerHTML = "Please enter a ticket description.";

        return;

    }

    result.innerHTML = "Analyzing ticket...";

    try {

        const response = await fetch("/api/tickets", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                description: description
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Request failed");
        }

        let sources = "";

        data.sources.forEach(source => {

            sources += `
                <li>
                    ${source.document}
                    - Page: ${source.page}
                    - Relevance: ${source.relevance}
                </li>
            `;

        });

        result.innerHTML = `

            <h3>Ticket Analysis</h3>

            <p><b>Ticket ID:</b> ${data.ticket_id}</p>

            <p><b>Application:</b> ${data.application}</p>

            <p><b>Category:</b> ${data.category}</p>

            <p><b>Priority:</b> ${data.priority}</p>

            <hr>

            <h3>AI Suggested Resolution</h3>

            <p>${data.answer}</p>

            <h3>Sources</h3>

            <ul>${sources}</ul>

        `;

    }

    catch(error) {

        result.innerHTML = "Error: " + error.message;

    }

}


async function uploadDocument() {

    const file = document
        .getElementById("documentInput")
        .files[0];

    const result = document.getElementById("uploadResult");

    if (!file) {

        result.innerText = "Please select a document.";

        return;

    }

    const formData = new FormData();

    formData.append("file", file);

    result.innerText = "Uploading and indexing...";

    try {

        const response = await fetch("/api/upload", {

            method: "POST",

            body: formData

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed");
        }

        result.innerText = data.message;

    }

    catch(error) {

        result.innerText = "Error: " + error.message;

    }

}


async function loadAnalytics() {

    const result = document.getElementById("analytics");

    try {

        const response = await fetch("/api/stats");

        const data = await response.json();

        result.innerHTML = `

            <h3>Total Tickets: ${data.total_tickets}</h3>

            <h4>Applications</h4>

            <pre>${JSON.stringify(data.applications, null, 2)}</pre>

            <h4>Priorities</h4>

            <pre>${JSON.stringify(data.priorities, null, 2)}</pre>

            <h4>Categories</h4>

            <pre>${JSON.stringify(data.categories, null, 2)}</pre>

        `;

    }

    catch(error) {

        result.innerText = "Unable to load analytics.";

    }

}
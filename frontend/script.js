
const API_URL = "http://127.0.0.1:8000/api";

let allEmails = [];
let activeFilter = "all";

// =====================================
// 1. LOAD EMAILS FROM BACKEND
// =====================================

async function loadEmails() {
    const emailList = document.getElementById("emailList");

    emailList.innerHTML = "<p>Loading emails...</p>";

    try {
        const response = await fetch(`${API_URL}/emails`);

        if (!response.ok) {
            throw new Error("Could not retrieve emails");
        }

        const data = await response.json();

       allEmails = data.emails || [];

updateStatistics();
updateAnalytics();
displayEmails();

    } catch (error) {
        console.error("Email loading error:", error);

        emailList.innerHTML = `
            <p>Unable to connect to MailMind backend.
            Please make sure your FastAPI server is running.</p>
        `;
    }
}

// =====================================
// 2. UPDATE DASHBOARD STATISTICS
// =====================================

function updateStatistics() {

    const total = allEmails.length;

    const important = allEmails.filter(email =>
        (email.ai_category || "").toLowerCase() === "important"
    ).length;

    const highPriority = allEmails.filter(email =>
        (email.ai_priority || "").toUpperCase() === "HIGH"
    ).length;

    const normal = allEmails.filter(email =>
        (email.ai_category || "").toLowerCase() === "normal"
    ).length;

    document.getElementById("totalEmails").textContent = total;

    document.getElementById("importantEmails").textContent = important;

    document.getElementById("highPriority").textContent = highPriority;

    document.getElementById("normalEmails").textContent = normal;
}

// =====================================
// 3. DISPLAY EMAILS
// =====================================

function displayEmails() {

    const emailList = document.getElementById("emailList");

    let filteredEmails = [...allEmails];

    // Apply sidebar filter
    if (activeFilter === "important") {
        filteredEmails = filteredEmails.filter(email =>
            (email.ai_category || "").toLowerCase() === "important"
        );
    }

    if (activeFilter === "high") {
        filteredEmails = filteredEmails.filter(email =>
            (email.ai_priority || "").toUpperCase() === "HIGH"
        );
    }

    // Apply search
    const searchText = document.getElementById("searchInput")
        .value.toLowerCase();

    filteredEmails = filteredEmails.filter(email => {

        const subject = email.subject || "";
        const sender = email.sender || "";
        const summary = email.ai_summary || "";

        return (
            subject.toLowerCase().includes(searchText) ||
            sender.toLowerCase().includes(searchText) ||
            summary.toLowerCase().includes(searchText)
        );
    });

    if (filteredEmails.length === 0) {
        emailList.innerHTML = "<p>No emails found.</p>";
        return;
    }

    emailList.innerHTML = filteredEmails.map(email => {

        const subject = escapeHTML(email.subject || "No Subject");
        const sender = escapeHTML(email.sender || "Unknown Sender");

        const summary = escapeHTML(
            email.ai_summary ||
            email.snippet ||
            email.body ||
            "No summary available."
        );

        const category = escapeHTML(
            email.ai_category || "Unclassified"
        );

        const priority = escapeHTML(
            (email.ai_priority || "Unknown").toUpperCase()
        );

        const date = formatDate(email.received_at);

        const priorityClass = priority.toLowerCase();

        return `
            <div class="email-card">

                <div class="email-header">
                    <div>
                        <h3>${subject}</h3>
                        <p class="sender">${sender}</p>
                    </div>

                    <span class="priority ${priorityClass}">
                        ${priority}
                    </span>
                </div>

                <p class="email-summary">${summary}</p>

                <div class="email-footer">
                    <span class="category">
                        ${category}
                    </span>

                    <span class="email-date">
                        ${date}
                    </span>
                </div>
<button
    class="view-email-btn"
    data-email-id="${escapeHTML(email.gmail_message_id || "")}"
>
    View Full Email →
</button>
            </div>
        `;

    }).join("");
}

// =====================================
// 4. SEARCH EMAILS
// =====================================

document.getElementById("searchInput")
    .addEventListener("input", displayEmails);

// =====================================
// 5. SIDEBAR FILTERS
// =====================================

document.querySelectorAll(".sidebar nav a")
    .forEach(link => {

        link.addEventListener("click", function(event) {

            event.preventDefault();

            document.querySelectorAll(".sidebar nav a")
                .forEach(item => item.classList.remove("active"));

            this.classList.add("active");

            const label = this.textContent.trim().toLowerCase();

            if (label.includes("important")) {
                activeFilter = "important";
            }
            else if (label.includes("high priority")) {
                activeFilter = "high";
            }
            else {
                activeFilter = "all";
            }

            displayEmails();
        });
    });

// =====================================
// 6. SYNCHRONIZE GMAIL
// =====================================

document.getElementById("syncButton")
    .addEventListener("click", async function() {

        const button = this;

        button.disabled = true;
        button.textContent = "Syncing...";

        try {

            const response = await fetch(`${API_URL}/emails/sync`, {
                method: "POST"
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Synchronization failed");
            }

            alert("Gmail synchronization completed!");

            await loadEmails();

        } catch (error) {

            console.error("Sync error:", error);

            alert("Could not synchronize Gmail. Check your backend.");

        } finally {

            button.disabled = false;
            button.textContent = "↻ Sync Emails";
        }
    });

// =====================================
// 7. FORMAT EMAIL DATE
// =====================================

function formatDate(dateValue) {

    if (!dateValue) {
        return "Date unavailable";
    }

    const date = new Date(dateValue);

    if (isNaN(date.getTime())) {
        return "Date unavailable";
    }

    return date.toLocaleDateString("en-IN", {
        day: "numeric",
        month: "short",
        year: "numeric"
    });
}

// =====================================
// 8. PREVENT HTML INJECTION
// =====================================

function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, character => {

        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[character];
    });
}

// =====================================
// 9. INITIALIZE DASHBOARD
// =====================================

loadEmails();

// =====================================
// 10. OPEN EMAIL DETAILS
// =====================================

document.getElementById("emailList").addEventListener("click", function(event) {

    const button = event.target.closest(".view-email-btn");

    if (!button) return;

    const emailId = button.dataset.emailId;

    const email = allEmails.find(item =>
        item.gmail_message_id === emailId
    );

    if (!email) {
        alert("Email details not found.");
        return;
    }

    document.getElementById("detailSubject").textContent =
        email.subject || "No Subject";

    document.getElementById("detailSender").textContent =
        "From: " + (email.sender || "Unknown Sender");

    document.getElementById("detailDate").textContent =
        "Received: " + formatDate(email.received_at);

    document.getElementById("detailSummary").textContent =
        email.ai_summary || "No AI summary available.";

    document.getElementById("detailCategory").textContent =
        "Category: " + (email.ai_category || "Unclassified");

    document.getElementById("detailPriority").textContent =
        "Priority: " + (email.ai_priority || "Unknown");

    document.getElementById("detailBody").textContent =
        email.body || email.snippet || "Email body is unavailable.";

    document.getElementById("emailModal").style.display = "block";
});


// =====================================
// 11. CLOSE EMAIL DETAILS
// =====================================

document.getElementById("closeModal").addEventListener("click", function() {

    document.getElementById("emailModal").style.display = "none";

});


// Close popup when clicking outside it

document.getElementById("emailModal").addEventListener("click", function(event) {

    if (event.target === this) {
        this.style.display = "none";
    }

});

// =====================================
// 12. AI EMAIL ANALYTICS
// =====================================

let categoryChart = null;
let priorityChart = null;


// =====================================
// 13. UPDATE ANALYTICS
// =====================================

function updateAnalytics() {

    updateCategoryChart();
    updatePriorityChart();
    updateProcessingStats();

}


// =====================================
// 14. EMAIL CATEGORY CHART
// =====================================

function updateCategoryChart() {

    const important = allEmails.filter(email =>
        (email.ai_category || "").toLowerCase() === "important"
    ).length;

    const normal = allEmails.filter(email =>
        (email.ai_category || "").toLowerCase() === "normal"
    ).length;

    const canvas = document.getElementById("categoryChart");

    if (!canvas || typeof Chart === "undefined") return;

    if (categoryChart) {
        categoryChart.destroy();
    }

    categoryChart = new Chart(canvas, {

        type: "doughnut",

        data: {
            labels: ["Important", "Normal"],

            datasets: [{
                data: [important, normal],
                backgroundColor: ["#7061e9", "#a9b2c8"],
                borderWidth: 0
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    position: "bottom"
                }
            }
        }

    });

}


// =====================================
// 15. EMAIL PRIORITY CHART
// =====================================

function updatePriorityChart() {

    const high = allEmails.filter(email =>
        (email.ai_priority || "").toUpperCase() === "HIGH"
    ).length;

    const medium = allEmails.filter(email =>
        (email.ai_priority || "").toUpperCase() === "MEDIUM"
    ).length;

    const low = allEmails.filter(email =>
        (email.ai_priority || "").toUpperCase() === "LOW"
    ).length;

    const canvas = document.getElementById("priorityChart");

    if (!canvas || typeof Chart === "undefined") return;

    if (priorityChart) {
        priorityChart.destroy();
    }

    priorityChart = new Chart(canvas, {

        type: "doughnut",

        data: {
            labels: ["High", "Medium", "Low"],

            datasets: [{
                data: [high, medium, low],
                backgroundColor: ["#ed6666", "#f2b84b", "#43b77a"],
                borderWidth: 0
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    position: "bottom"
                }
            }
        }

    });

}


// =====================================
// 16. AI PROCESSING STATISTICS
// =====================================

function updateProcessingStats() {

    const summaryCompleted = allEmails.filter(email =>
        email.ai_summary_status === "completed"
    ).length;

    const classificationCompleted = allEmails.filter(email =>
        email.ai_category_status === "completed"
    ).length;

    const priorityCompleted = allEmails.filter(email =>
        email.ai_priority_status === "completed"
    ).length;

    const skipped = allEmails.filter(email =>
        email.ai_summary_status === "skipped_empty_body"
    ).length;

    const processingStats = document.getElementById("processingStats");

    if (!processingStats) return;

    processingStats.innerHTML = `

        <div class="processing-row">
            <span>Summaries Completed</span>
            <strong>${summaryCompleted}</strong>
        </div>

        <div class="processing-row">
            <span>Classifications Completed</span>
            <strong>${classificationCompleted}</strong>
        </div>

        <div class="processing-row">
            <span>Priorities Detected</span>
            <strong>${priorityCompleted}</strong>
        </div>

        <div class="processing-row">
            <span>Emails Skipped</span>
            <strong>${skipped}</strong>
        </div>

        <div class="processing-row">
            <span>Total Emails</span>
            <strong>${allEmails.length}</strong>
        </div>

    `;

}

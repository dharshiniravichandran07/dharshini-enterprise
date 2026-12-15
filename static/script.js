// DATE FORMAT: YYYY-MM-DD TO DD-MM-YYYY
function formatDOB(date) {

    if (!date) {
        return "Not Provided";
    }

    return date.split("-").reverse().join("-");
}


// CHECK APPLICATION STATUS
document.getElementById("statusForm")?.addEventListener("submit", function(event) {

    event.preventDefault();

    let applicationId = document.getElementById("applicationId").value;
    let result = document.getElementById("result");

    if (applicationId.trim() === "") {
        result.innerHTML = "Please enter Application ID";
        return;
    }

    result.innerHTML = "Checking application status...";

    fetch("/check-status/" + encodeURIComponent(applicationId))
        .then(response => response.json())
        .then(data => {

            if (data.status) {

                result.innerHTML = `
                    <h3>Application Details</h3>
                    <p>Name: ${data.name}</p>
                    <p>Job Role: ${data.role}</p>
                    <p>Date of Birth: ${formatDOB(data.date_of_birth)}</p>
                    <p>Status: <span id="statusText">${data.status}</span></p>
                `;

                let statusText = document.getElementById("statusText");

                if (data.status === "Application Received") {
                    statusText.className = "status-received";
                }
                else if (data.status === "Under Review") {
                    statusText.className = "status-review";
                }
                else if (data.status === "Selected") {
                    statusText.className = "status-selected";
                }
                else if (data.status === "Rejected") {
                    statusText.className = "status-rejected";
                }

            } else {
                result.innerHTML = "Application ID not found.";
            }

        })
        .catch(error => {
            result.innerHTML = "Something went wrong!";
        });

});


// REGISTER APPLICATION
document.getElementById("registerForm")?.addEventListener("submit", function(event) {

    event.preventDefault();

    let form = this;
    let message = document.getElementById("message");

    fetch("/register", {
        method: "POST",
        body: new FormData(form)
    })
    .then(response => response.json())
    .then(data => {

        message.innerHTML = data.message;

        if (data.message === "Registration Successful!") {
            form.reset();
        }

    })
    .catch(error => {
        message.innerHTML = "Something went wrong!";
    });

});


// UPDATE APPLICATION STATUS
document.getElementById("adminForm")?.addEventListener("submit", function(event) {

    event.preventDefault();

    let applicationId = document.getElementById("applicationId").value;
    let status = document.getElementById("status").value;

    let formData = new FormData();

    formData.append("application_id", applicationId);
    formData.append("status", status);

    fetch("/update-status", {
        method: "POST",
        body: formData
    })
    .then(response => response.json())
    .then(data => {

        document.getElementById("message").innerHTML = data.message;

        loadApplications();

        this.reset();

    })
    .catch(error => {
        document.getElementById("message").innerHTML = "Something went wrong!";
    });

});


// STORE ALL APPLICATIONS
let allApplications = [];


// SEARCH AND FILTER APPLICATIONS
function filterApplications() {

    let searchValue = document.getElementById("searchInput").value.toLowerCase();
    let statusValue = document.getElementById("filterStatus").value;

    let filteredData = allApplications.filter(application => {

        let searchMatch =
            application.application_id.toLowerCase().includes(searchValue) ||
            application.name.toLowerCase().includes(searchValue) ||
            application.role.toLowerCase().includes(searchValue) ||
            (application.date_of_birth || "").toLowerCase().includes(searchValue);

        let statusMatch =
            statusValue === "" || application.status === statusValue;

        return searchMatch && statusMatch;

    });

    displayApplications(filteredData);
}


// DISPLAY APPLICATIONS IN TABLE
function displayApplications(data) {

    let applicationList = document.getElementById("applicationList");

    if (!applicationList) return;

    applicationList.innerHTML = "";

    if (data.length === 0) {

        applicationList.innerHTML = `
            <tr>
                <td colspan="5">No Applications Found</td>
            </tr>
        `;

        return;
    }

    data.forEach(application => {

        let row = `
            <tr>
                <td>${application.application_id}</td>
                <td>${application.name}</td>
                <td>${application.role}</td>
                <td>${formatDOB(application.date_of_birth)}</td>
                <td>${application.status}</td>
            </tr>
        `;

        applicationList.innerHTML += row;

    });

}


// LOAD ALL APPLICATIONS AND DASHBOARD COUNTS
function loadApplications() {

    let applicationList = document.getElementById("applicationList");

    if (!applicationList) return;

    fetch("/applications", { cache: "no-store" })
        .then(response => response.json())
        .then(data => {

            allApplications = data;

            // TOTAL APPLICATIONS
            document.getElementById("totalCount").innerText = data.length;

            // APPLICATION RECEIVED
            document.getElementById("receivedCount").innerText =
                data.filter(app => app.status === "Application Received").length;

            // UNDER REVIEW
            document.getElementById("reviewCount").innerText =
                data.filter(app => app.status === "Under Review").length;

            // SELECTED
            document.getElementById("selectedCount").innerText =
                data.filter(app => app.status === "Selected").length;

            // REJECTED
            document.getElementById("rejectedCount").innerText =
                data.filter(app => app.status === "Rejected").length;

            // DISPLAY ALL APPLICATIONS
            filterApplications();

        })
        .catch(error => {
            console.log("Error loading applications:", error);
        });

}


// SEARCH INPUT EVENT
document.getElementById("searchInput")?.addEventListener("input", filterApplications);


// STATUS FILTER EVENT
document.getElementById("filterStatus")?.addEventListener("change", filterApplications);


// PAGE LOAD
document.addEventListener("DOMContentLoaded", loadApplications);
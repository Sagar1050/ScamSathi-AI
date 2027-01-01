const alertMessage =
    document.getElementById("alertMessage");

const alertDetails =
    document.getElementById("alertDetails");

const alertRecipient =
    document.getElementById("alertRecipient");

const alertRiskScore =
    document.getElementById("alertRiskScore");

const responseButtons =
    document.querySelectorAll("[data-response]");

const alertToken =
    window.location.pathname.split("/").pop();

const alertApiUrl =
    "/api/safety-alerts/recipient/" +
    encodeURIComponent(alertToken);


// ========================================
// LOAD SAFETY ALERT
// ========================================

async function loadSafetyAlert() {

    try {

        const response = await fetch(alertApiUrl);

        const data = await response.json();

        if (!response.ok || !data.success) {

            throw new Error(
                data.error || "Unable to load alert."
            );

        }

        if (data.status === "acknowledged") {

            alertMessage.textContent =
                "This demo alert has already been answered.";

            return;

        }

        alertRecipient.textContent =
            data.contact_name;

        alertRiskScore.textContent =
            data.risk_score + "/100";

        alertMessage.textContent =
            "Demo safety alert received.";

        alertDetails.hidden = false;

    } catch (error) {

        alertMessage.textContent =
            error.message;

        alertDetails.hidden = true;

    }

}


// ========================================
// SEND SAFETY RESPONSE
// ========================================

async function sendSafetyResponse(responseCode) {

    responseButtons.forEach(button => {
        button.disabled = true;
    });

    try {

        const response = await fetch(alertApiUrl, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                response_code: responseCode
            })

        });

        const data = await response.json();

        if (!response.ok || !data.success) {

            throw new Error(
                data.error || "Unable to save response."
            );

        }

        alertDetails.hidden = true;

        alertMessage.textContent =
            "Demo response recorded successfully. " +
            data.response_message;

    } catch (error) {

        alertMessage.textContent =
            error.message;

        responseButtons.forEach(button => {
            button.disabled = false;
        });

    }

}


responseButtons.forEach(button => {

    button.addEventListener("click", () => {

        sendSafetyResponse(
            button.dataset.response
        );

    });

});


loadSafetyAlert();
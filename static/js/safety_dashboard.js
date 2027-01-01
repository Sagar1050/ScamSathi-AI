function renderSafetyAlert(data, container, language) {

    if (data.risk_level !== "High") {
        return;
    }

    const panel = document.createElement("section");
    panel.className = "safety-dashboard-panel";

    const heading = document.createElement("h2");
    heading.textContent = "Reach Someone You Trust";

    const description = document.createElement("p");
    description.textContent =
        "Pause before taking any financial action. " +
        "You can request help from an accepted demo trusted contact.";

    const demoNotice = document.createElement("p");
    demoNotice.className = "safety-demo-notice";
    demoNotice.textContent =
        "Demonstration mode: No real SMS or external notification is sent.";

    const contactSelect = document.createElement("select");
    contactSelect.disabled = true;

    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = "Select a trusted contact";
    contactSelect.appendChild(placeholder);

    const consentLabel = document.createElement("label");
    consentLabel.className = "safety-consent-label";

    const consentCheckbox = document.createElement("input");
    consentCheckbox.type = "checkbox";

    consentLabel.appendChild(consentCheckbox);

    consentLabel.appendChild(document.createTextNode(
        " I consent to sharing this risk score and risk level " +
        "with my selected demo trusted contact. " +
        "My original conversation will not be shared."
    ));

    const generateButton = document.createElement("button");
    generateButton.type = "button";
    generateButton.className = "safety-generate-button";
    generateButton.textContent = "Generate Demo Safety Alert";
    generateButton.disabled = true;

    const statusMessage = document.createElement("p");
    statusMessage.className = "safety-status-message";
    statusMessage.setAttribute("role", "status");

    const output = document.createElement("div");
    output.className = "safety-alert-output";

    const manageContacts = document.createElement("a");
    manageContacts.href = "/trusted-contacts";
    manageContacts.textContent = "Manage Trusted Contacts";

    let alertId = null;
    let pollingTimer = null;
    let checking = false;
    let generating = false;

    panel.append(
        heading,
        description,
        demoNotice,
        contactSelect,
        consentLabel,
        generateButton,
        statusMessage,
        output,
        manageContacts
    );

    container.appendChild(panel);


    // ENABLE BUTTON ONLY AFTER CONSENT

    function updateButton() {

        generateButton.disabled =
            generating ||
            alertId !== null ||
            !contactSelect.value ||
            !consentCheckbox.checked;

    }

    contactSelect.addEventListener("change", updateButton);

    consentCheckbox.addEventListener("change", updateButton);


    // LOAD ACCEPTED TRUSTED CONTACTS

    async function loadEligibleContacts() {

        try {

            const response = await fetch(
                "/api/eligible-contacts"
            );

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error("Unable to load contacts.");
            }

            if (result.contacts.length === 0) {

                statusMessage.textContent =
                    "No accepted demo contacts available. " +
                    "Please complete a demo invitation first.";

                return;

            }

            result.contacts.forEach(contact => {

                const option = document.createElement("option");

                option.value = contact.contact_id;

                option.textContent =
                    contact.name + " (" + contact.relationship + ")";

                contactSelect.appendChild(option);

            });

            contactSelect.disabled = false;

            statusMessage.textContent =
                "Select a contact and provide your consent.";

            updateButton();

        } catch (error) {

            statusMessage.textContent = error.message;

        }

    }


    // STOP AUTOMATIC RESPONSE CHECKING

    function stopPolling() {

        if (pollingTimer !== null) {

            clearInterval(pollingTimer);

            pollingTimer = null;

        }

    }


    // CHECK TRUSTED CONTACT RESPONSE

    async function checkAlertStatus() {

        if (!panel.isConnected) {

            stopPolling();

            return;

        }

        if (!alertId || checking) {
            return;
        }

        checking = true;

        try {

            const response = await fetch(
                "/api/safety-alerts/status/" +
                encodeURIComponent(alertId)
            );

            const result = await response.json();

            if (!response.ok || !result.success) {

                throw new Error(
                    result.error || "Unable to check alert."
                );

            }

            if (!panel.isConnected) {

                stopPolling();

                return;

            }

            if (result.status === "acknowledged") {

                stopPolling();

                statusMessage.textContent =
                    "Demo trusted contact response received!";

                const responseCard =
                    document.createElement("div");

                responseCard.className =
                    "safety-response-card";

                const responseHeading =
                    document.createElement("h3");

                responseHeading.textContent =
                    "Trusted Contact Response";

                const sender = document.createElement("p");

                sender.textContent =
                    "From: " + result.contact_name;

                const message = document.createElement("p");

                message.textContent =
                    result.response_message;

                responseCard.append(
                    responseHeading,
                    sender,
                    message
                );

                output.replaceChildren(responseCard);

            } else if (
                result.status === "expired" ||
                result.status === "revoked"
            ) {

                stopPolling();

                statusMessage.textContent =
                    "This demo alert is " + result.status + ".";

                output.replaceChildren();

            } else {

                statusMessage.textContent =
                    "Awaiting demo trusted contact response...";

            }

        } catch (error) {

            statusMessage.textContent =
                error.message + " Please try checking again.";

        } finally {

            checking = false;

        }

    }


    // GENERATE SAFETY ALERT

    generateButton.addEventListener("click", async () => {

        if (
            !contactSelect.value ||
            !consentCheckbox.checked ||
            generating ||
            alertId
        ) {
            return;
        }

        generating = true;

        contactSelect.disabled = true;
        consentCheckbox.disabled = true;

        updateButton();

        statusMessage.textContent =
            "Generating demo safety alert...";

        try {

            const response = await fetch(
                "/api/safety-alerts",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({

                        contact_id: contactSelect.value,

                        risk_score: data.risk_score,

                        consent: consentCheckbox.checked

                    })
                }
            );

            const result = await response.json();

            if (!response.ok || !result.success) {

                throw new Error(
                    result.error || "Unable to generate alert."
                );

            }

            alertId = result.alert_id;

            if (!panel.isConnected) {
                return;
            }

            const alertLink = document.createElement("a");

            alertLink.href = new URL(
                result.alert_url,
                window.location.origin
            ).href;

            alertLink.target = "_blank";

            alertLink.rel = "noopener noreferrer";

            alertLink.className = "safety-alert-link";

            alertLink.textContent =
                "Open Demo Recipient Alert";

            const checkButton =
                document.createElement("button");

            checkButton.type = "button";

            checkButton.className =
                "safety-check-button";

            checkButton.textContent =
                "Check Response Now";

            checkButton.addEventListener(
                "click",
                checkAlertStatus
            );

            output.replaceChildren(
                alertLink,
                checkButton
            );

            statusMessage.textContent =
                "Demo alert generated. Awaiting response...";

            pollingTimer = setInterval(
                checkAlertStatus,
                3000
            );

        } catch (error) {

            statusMessage.textContent = error.message;

        } finally {

            generating = false;

            if (!alertId) {

                contactSelect.disabled = false;
                consentCheckbox.disabled = false;

            }

            updateButton();

        }

    });

    loadEligibleContacts();

}
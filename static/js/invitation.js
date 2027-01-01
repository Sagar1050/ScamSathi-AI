const invitationMessage =
    document.getElementById("invitationMessage");

const invitationDetails =
    document.getElementById("invitationDetails");

const recipientName =
    document.getElementById("recipientName");

const acceptButton =
    document.getElementById("acceptButton");

const declineButton =
    document.getElementById("declineButton");

const token =
    window.location.pathname.split("/").pop();

const apiUrl =
    "/api/invitations/" + encodeURIComponent(token);


// LOAD INVITATION

async function loadInvitation() {

    try {

        const response = await fetch(apiUrl);

        const data = await response.json();

        if (!response.ok || !data.success) {

            throw new Error(
                data.error || "Invalid invitation."
            );

        }

        recipientName.textContent =
            data.contact_name;

        invitationMessage.textContent =
            "Demo invitation is ready.";

        invitationDetails.hidden = false;

    } catch (error) {

        invitationMessage.textContent =
            error.message;

        invitationDetails.hidden = true;

    }

}


// SUBMIT INVITATION RESPONSE

async function respondToInvitation(decision) {

    acceptButton.disabled = true;

    declineButton.disabled = true;

    try {

        const response = await fetch(apiUrl, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                decision: decision
            })

        });

        const data = await response.json();

        if (!response.ok || !data.success) {

            throw new Error(
                data.error || "Unable to respond."
            );

        }

        invitationDetails.hidden = true;

        if (decision === "accepted") {

            invitationMessage.textContent =
                "Demo invitation accepted successfully. " +
                "This is a simulated acceptance.";

        } else {

            invitationMessage.textContent =
                "Invitation declined. " +
                "No safety alerts will be generated " +
                "using this invitation.";

        }

    } catch (error) {

        invitationMessage.textContent =
            error.message;

        acceptButton.disabled = false;

        declineButton.disabled = false;

    }

}


acceptButton.addEventListener(
    "click",
    () => respondToInvitation("accepted")
);

declineButton.addEventListener(
    "click",
    () => respondToInvitation("declined")
);

loadInvitation();
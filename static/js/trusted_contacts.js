// ========================================
// SCAMSATHI AI - PERMANENT CONTACT SYSTEM
// ========================================

const trustedContactForm =
    document.getElementById("trustedContactForm");

const contactName =
    document.getElementById("contactName");

const contactPhone =
    document.getElementById("contactPhone");

const relationship =
    document.getElementById("relationship");

const contactConsent =
    document.getElementById("contactConsent");

const addContactButton =
    document.getElementById("addContactButton");

const cancelEditButton =
    document.getElementById("cancelEditButton");

const contactStatus =
    document.getElementById("contactStatus");

const trustedContactsList =
    document.getElementById("trustedContactsList");


// ========================================
// APPLICATION STATE
// ========================================

let trustedContacts = [];

let editingContactId = null;

let isBusy = false;


// ========================================
// API REQUEST HELPER
// ========================================

async function apiRequest(url, options = {}) {

    const response = await fetch(url, options);

    const data = await response.json();

    if (!response.ok || data.success !== true) {

        throw new Error(
            data.error || "Unable to complete request."
        );

    }

    return data;

}


// ========================================
// LOADING STATE
// ========================================

function setBusy(busy) {

    isBusy = busy;

    addContactButton.disabled = busy;

    cancelEditButton.disabled = busy;

    contactName.disabled = busy;

    contactPhone.disabled = busy;

    relationship.disabled = busy;

    contactConsent.disabled = busy;

    trustedContactsList
        .querySelectorAll("button")
        .forEach(button => {
            button.disabled = busy;
        });

}


// ========================================
// LOAD CONTACTS FROM DATABASE
// ========================================

async function loadTrustedContacts() {

    const data = await apiRequest(
        "/api/trusted-contacts"
    );

    if (!Array.isArray(data.contacts)) {

        throw new Error(
            "Invalid contact list received."
        );

    }

    trustedContacts = data.contacts;

    renderTrustedContacts();

}


// ========================================
// CREATE OR UPDATE CONTACT
// ========================================

trustedContactForm.addEventListener(
    "submit",
    async function (event) {

        event.preventDefault();

        if (isBusy) return;

        const payload = {

            name: contactName.value.trim(),

            phone: contactPhone.value.trim(),

            relationship: relationship.value,

            consent: contactConsent.checked

        };

        if (!payload.consent) {

            showContactStatus(
                "Consent is required.",
                "error"
            );

            return;

        }

        const isEditing =
            editingContactId !== null;

        const url = isEditing

            ? "/api/trusted-contacts/" +
              encodeURIComponent(editingContactId)

            : "/api/trusted-contacts";

        const method = isEditing
            ? "PUT"
            : "POST";

        setBusy(true);

        addContactButton.textContent =
            "Saving Contact...";

        let saved = false;

        try {

            const data = await apiRequest(
                url,
                {
                    method: method,

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify(payload)
                }
            );

            saved = true;

            resetContactForm();

            await loadTrustedContacts();

            showContactStatus(
                data.message ||
                "Contact saved successfully.",
                "success"
            );

        } catch (error) {

            showContactStatus(

                saved

                    ? "Contact saved, but the list could not be refreshed. Reload the page."

                    : error.message,

                "error"
            );

        } finally {

            setBusy(false);

            addContactButton.textContent =
                editingContactId !== null

                    ? "Save Changes"

                    : "Add Trusted Contact";

        }

    }
);


// ========================================
// DISPLAY STATUS
// ========================================

function showContactStatus(message, type) {

    contactStatus.hidden = false;

    contactStatus.className =
        "contact-status-" + type;

    contactStatus.textContent = message;

}


// ========================================
// SAFE HTML ELEMENT CREATION
// ========================================

function createContactElement(
    tag,
    className,
    text
) {

    const element =
        document.createElement(tag);

    if (className) {

        element.className = className;

    }

    if (text !== undefined) {

        element.textContent = text;

    }

    return element;

}


// ========================================
// MASK MOBILE NUMBER
// ========================================

function maskPhone(phone) {

    if (
        typeof phone !== "string" ||
        !/^\+91[6-9][0-9]{9}$/.test(phone)
    ) {

        return "Unavailable";

    }

    return "+91 ******" + phone.slice(-4);

}


// ========================================
// DISPLAY CONTACTS
// ========================================

function renderTrustedContacts() {

    trustedContactsList.replaceChildren();

    if (trustedContacts.length === 0) {

        const emptyBox = createContactElement(
            "div",
            "empty-contacts"
        );

        emptyBox.appendChild(
            createContactElement(
                "span",
                "",
                "👥"
            )
        );

        emptyBox.appendChild(
            createContactElement(
                "h3",
                "",
                "No contacts added yet"
            )
        );

        emptyBox.appendChild(
            createContactElement(
                "p",
                "",
                "Add a trusted contact using the registration form."
            )
        );

        trustedContactsList.appendChild(emptyBox);

        return;

    }

    trustedContacts.forEach(contact => {

        const card = createContactElement(
            "article",
            "contact-item"
        );

        const header = createContactElement(
            "div",
            "contact-item-header"
        );

        const avatar = createContactElement(
            "div",
            "contact-avatar",
            contact.name.charAt(0).toUpperCase()
        );

        const information = createContactElement(
            "div",
            "contact-information"
        );

        information.appendChild(
            createContactElement(
                "h3",
                "contact-name",
                contact.name
            )
        );

        information.appendChild(
            createContactElement(
                "p",
                "contact-relationship",
                contact.relationship
            )
        );

        header.appendChild(avatar);

        header.appendChild(information);

        card.appendChild(header);

        card.appendChild(
            createContactElement(
                "p",
                "contact-phone",
                "Mobile: " + maskPhone(contact.phone)
            )
        );


        // Verification status

        const status =
            contact.verification_status;

        let statusText =
            "Verification Pending";

        let statusClass =
            "verification-pending";

        if (status === "verified") {

            statusText = "Verified";

            statusClass =
                "verification-verified";

        } else if (status === "declined") {

            statusText = "Invitation Declined";

            statusClass =
                "verification-declined";

        }

        card.appendChild(
            createContactElement(
                "span",
                "contact-verification " + statusClass,
                statusText
            )
        );


        // Contact action buttons

        const actions = createContactElement(
            "div",
            "contact-actions"
        );

        const editButton = createContactElement(
            "button",
            "contact-edit-btn",
            "Edit Contact"
        );

        editButton.type = "button";

        editButton.disabled = isBusy;

        editButton.addEventListener(
            "click",
            () => startEditingContact(contact.contact_id)
        );

        const removeButton = createContactElement(
            "button",
            "contact-remove-btn",
            "Remove Contact"
        );

        removeButton.type = "button";

        removeButton.disabled = isBusy;

        removeButton.addEventListener(
            "click",
            () => removeTrustedContact(contact.contact_id)
        );
        const inviteButton = createContactElement(
    "button",
    "contact-edit-btn",
    "Generate Demo Invitation"
);

inviteButton.type = "button";

inviteButton.disabled = isBusy;

inviteButton.addEventListener(
    "click",
    () => generateContactInvitation(
        contact.contact_id
    )
);

actions.appendChild(inviteButton);

        actions.appendChild(editButton);

        actions.appendChild(removeButton);

        card.appendChild(actions);

        trustedContactsList.appendChild(card);

    });

}


// ========================================
// START EDITING CONTACT
// ========================================

function startEditingContact(contactId) {

    if (isBusy) return;

    const contact = trustedContacts.find(
        item => item.contact_id === contactId
    );

    if (!contact) {

        showContactStatus(
            "Contact not found.",
            "error"
        );

        return;

    }

    editingContactId = contact.contact_id;

    contactName.value = contact.name;

    contactPhone.value = contact.phone;

    relationship.value = contact.relationship;

    // Require fresh consent for the update

    contactConsent.checked = false;

    addContactButton.textContent =
        "Save Changes";

    cancelEditButton.hidden = false;

    showContactStatus(
        "Editing contact. Confirm consent before saving.",
        "loading"
    );

    contactName.focus();

}


// ========================================
// RESET FORM
// ========================================

function resetContactForm() {

    editingContactId = null;

    trustedContactForm.reset();

    addContactButton.textContent =
        "Add Trusted Contact";

    cancelEditButton.hidden = true;

}


// ========================================
// CANCEL EDITING
// ========================================

cancelEditButton.addEventListener(
    "click",
    function () {

        if (isBusy) return;

        resetContactForm();

        contactStatus.hidden = true;

    }
);


// ========================================
// DELETE CONTACT FROM DATABASE
// ========================================

async function removeTrustedContact(contactId) {

    if (isBusy) return;

    const confirmed = window.confirm(
        "Permanently remove this trusted contact?"
    );

    if (!confirmed) return;

    setBusy(true);

    let deleted = false;

    try {

        const data = await apiRequest(

            "/api/trusted-contacts/" +
            encodeURIComponent(contactId),

            {
                method: "DELETE"
            }

        );

        deleted = true;

        if (editingContactId === contactId) {

            resetContactForm();

        }

        await loadTrustedContacts();

        showContactStatus(
            data.message ||
            "Contact deleted successfully.",
            "success"
        );

    } catch (error) {

        showContactStatus(

            deleted

                ? "Contact deleted, but the list could not be refreshed. Reload the page."

                : error.message,

            "error"
        );

    } finally {

        setBusy(false);

    }

}


// ========================================
// INITIALIZE PAGE
// ========================================

async function initializeContactPage() {

    setBusy(true);

    try {

        await loadTrustedContacts();

    } catch (error) {

        trustedContactsList.textContent =
            "Unable to load saved contacts.";

        showContactStatus(
            error.message,
            "error"
        );

    } finally {

        setBusy(false);

    }

}

initializeContactPage();
async function generateContactInvitation(contactId) {

    if (isBusy) return;

    const confirmed = window.confirm(
        "Generate a demo invitation? " +
        "Previous invitations will be revoked."
    );

    if (!confirmed) return;

    setBusy(true);

    try {

        const data = await apiRequest(

            "/api/trusted-contacts/" +
            encodeURIComponent(contactId) +
            "/invite",

            {
                method: "POST"
            }

        );

        showContactStatus(
            "Demo invitation generated successfully.",
            "success"
        );

        const invitationUrl = new URL(
            data.invitation_url,
            window.location.origin
        );

        const invitationLink = createContactElement(
            "a",
            "demo-invitation-link",
            "Open Demo Invitation"
        );

        invitationLink.href = invitationUrl.href;

        invitationLink.target = "_blank";

        invitationLink.rel = "noopener noreferrer";

        contactStatus.appendChild(
            document.createElement("br")
        );

        contactStatus.appendChild(invitationLink);

    } catch (error) {

        showContactStatus(
            error.message,
            "error"
        );

    } finally {

        setBusy(false);

    }

}
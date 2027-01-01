// ========================================
// SCAMSATHI AI - FRONTEND FUNCTIONALITY
// ========================================
const allowAI = document.getElementById("allowAI");
const analysisForm = document.getElementById("analysisForm");
const conversationInput = document.getElementById("conversation");
const languageInput = document.getElementById("language");
const resultContainer = document.getElementById("result");
const analyseButton = document.querySelector(".analyse-btn");


// ========================================
// FORM SUBMISSION
// ========================================

analysisForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const conversation = conversationInput.value.trim();
    const language = languageInput.value;

    if (conversation.length < 10) {

        showMessage(
            "Please enter at least 10 characters.",
            "#fca5a5"
        );

        return;
    }

    if (conversation.length > 10000) {

        showMessage(
            "Conversation exceeds the character limit.",
            "#fca5a5"
        );

        return;
    }

    analyseButton.disabled = true;
    analyseButton.textContent = "Analysing Conversation...";

    showMessage(
        "ScamSathi AI is analysing your conversation...",
        "#2dd4bf"
    );

    try {

        const response = await fetch("/api/analyse", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                conversation: conversation,
                language: language,
                allow_ai: allowAI.checked
            })

        });

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error || "Analysis failed."
            );

        }

        displayResults(data, conversation, language);

    } catch (error) {

        showMessage(
            "Unable to complete analysis. " + error.message,
            "#fca5a5"
        );

    } finally {

        analyseButton.disabled = false;
        analyseButton.textContent = "Analyse Conversation";

    }

});


// ========================================
// DISPLAY STATUS MESSAGE
// ========================================

function showMessage(message, color) {

    resultContainer.hidden = false;
    resultContainer.replaceChildren();

    const paragraph = document.createElement("p");

    paragraph.textContent = message;
    paragraph.style.color = color;

    resultContainer.appendChild(paragraph);

}


// ========================================
// CREATE HTML ELEMENT
// ========================================

function createElement(tag, className, text) {

    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== undefined) {
        element.textContent = text;
    }

    return element;

}


// ========================================
// DISPLAY ADVANCED RESULTS
// ========================================

function displayResults(data, conversation, language = "en") {

    const t = key => translate(key, language);
    resultContainer.lang = language;

    resultContainer.hidden = false;
    resultContainer.replaceChildren();

    const heading = createElement(
        "h2",
        "result-heading",
        t("reportTitle")
    );

    resultContainer.appendChild(heading);

    // Validate risk score

    const validScore = Number.isInteger(data.risk_score) &&
        data.risk_score >= 0 && data.risk_score <= 100;
    const score = validScore ? data.risk_score : null;

    const riskLevel = validScore && ["High", "Medium", "Low"]
        .includes(data.risk_level)
        ? data.risk_level
        : "Unknown";

    const riskClass = riskLevel.toLowerCase();

    const techniques = Array.isArray(data.techniques)
        ? data.techniques
        : [];

    // Risk summary card

    const riskCard = createElement(
        "div",
        "risk-summary " + riskClass
    );

    const riskCircle = createElement(
        "div",
        "risk-circle"
    );

    riskCircle.style.setProperty(
        "--score",
        (score ?? 0) + "%"
    );

    const circleInner = createElement(
        "div",
        "risk-circle-inner"
    );

    circleInner.appendChild(
        createElement("strong", "score-number", score ?? "N/A")
    );

    circleInner.appendChild(
        createElement("span", "score-label", t("riskScore"))
    );

    riskCircle.appendChild(circleInner);

    const riskInformation = createElement(
        "div",
        "risk-information"
    );

    riskInformation.appendChild(
        createElement(
            "h3",
            "risk-title",
            t(({ High: "highRisk", Medium: "mediumRisk", Low: "lowRisk", Unknown: "unknownRisk" })[riskLevel])
        )
    );

    riskInformation.appendChild(
        createElement(
            "p",
            "",
            techniques.length + " " + t("categoriesDetected")
        )
    );

    riskInformation.appendChild(
        createElement(
            "p",
            "score-disclaimer",
            t("scoreDisclaimer")
        )
    );

    riskCard.appendChild(riskCircle);
    riskCard.appendChild(riskInformation);

    resultContainer.appendChild(riskCard);
    displayDetectionScores(data, resultContainer, language);
    renderSafetyAlert(data, resultContainer, language);


    // Highlighted conversation

    resultContainer.appendChild(
        createElement(
            "h3",
            "result-section-title",
            t("highlightedConversation")
        )
    );

    const highlightedBox = createElement(
        "div",
        "highlighted-conversation"
    );

    highlightConversation(
        conversation,
        techniques,
        highlightedBox
    );

    resultContainer.appendChild(highlightedBox);


    // Manipulation technique cards

    resultContainer.appendChild(
        createElement(
            "h3",
            "result-section-title",
            t("detectedTechniques")
        )
    );

    if (techniques.length === 0) {

        resultContainer.appendChild(
            createElement(
                "p",
                "no-detection",
                t("noDetection") + " " + t("finalDisclaimer")
            )
        );

    }

    techniques.forEach(function (technique) {

        const card = createElement(
            "div",
            "technique-card"
        );

        const translatedTechnique =
        translateTechnique(technique, language);
        card.appendChild(
            createElement(
                "h4",
                "technique-name",
                translatedTechnique.name
        )
    );

        if (Array.isArray(technique.evidence)) {

            const evidence = technique.evidence
                .filter(item => typeof item === "string")
                .join(", ");

            card.appendChild(
                createElement(
                    "p",
                    "technique-evidence",
                    t("evidence") + ": " + evidence
                )
            );

        }

        if (translatedTechnique.description) {
            card.appendChild(
            createElement(
            "p",
            "technique-description",
            translatedTechnique.description
        )
    );

}

        resultContainer.appendChild(card);

    });


    // Safety recommendation

    const recommendationCard = createElement(
        "div",
        "recommendation-card"
    );

    recommendationCard.appendChild(
        createElement(
            "h3",
            "",
            t("safetyAction")
        )
    );

    recommendationCard.appendChild(
        createElement(
            "p",
            "",
            data.recommendation ||
            "Verify the sender independently."
        )
    );

    resultContainer.appendChild(recommendationCard);


    // Analysis method

    resultContainer.appendChild(
        createElement(
            "p",
            "analysis-method",
            t("analysisMethod") + ": " +
            (data.ai_used === true ? t("hybridMode") :
                data.ai_note ? t("fallbackMode") : t("privacyMode"))
        )
    );

    // Language limitation

    if (data.language_note) {

        resultContainer.appendChild(
            createElement(
                "p",
                "analysis-method",
                data.language_note
            )
        );

    }

    // Final disclaimer

    resultContainer.appendChild(
        createElement(
            "p",
            "result-disclaimer",
            t("finalDisclaimer")
        )
    );

}


// ========================================
// HIGHLIGHT SUSPICIOUS PHRASES
// ========================================

function highlightConversation(text, techniques, container) {

    const phrases = [];

    techniques.forEach(function (technique) {

        if (Array.isArray(technique.evidence)) {

            technique.evidence.forEach(function (phrase) {

                if (
                    typeof phrase === "string" &&
                    phrase.trim()
                ) {
                    phrases.push(phrase);
                }

            });

        }

    });

    const uniquePhrases = [...new Set(phrases)];

    if (uniquePhrases.length === 0) {

        container.textContent = text;
        return;

    }

    // Match longer phrases first

    uniquePhrases.sort(
        (a, b) => b.length - a.length
    );

    // Escape special regular expression characters

    const escapedPhrases = uniquePhrases.map(
        phrase => phrase.replace(
            /[.*+?^${}()|[\]\\]/g,
            "\\$&"
        )
    );

    const pattern = new RegExp(
        escapedPhrases.join("|"),
        "gi"
    );

    let lastIndex = 0;

    for (const match of text.matchAll(pattern)) {

        const normalText = text.slice(
            lastIndex,
            match.index
        );

        container.appendChild(
            document.createTextNode(normalText)
        );

        const highlightedText = createElement(
            "mark",
            "suspicious-highlight",
            match[0]
        );

        container.appendChild(highlightedText);

        lastIndex = match.index + match[0].length;

    }

    container.appendChild(
        document.createTextNode(
            text.slice(lastIndex)
        )
    );

}

// ========================================
// INDIVIDUAL DETECTION SCORE CARDS
// ========================================

function displayDetectionScores(data, container, language = "en") {

    const t = key => translate(key, language);

    const scoreGrid = createElement(
        "div",
        "detection-score-grid"
    );

    // Python rule-based score

    const ruleCard = createScoreCard(
        t("pythonDetection"),
        data.rule_score,
        t("localAnalysis"),
        "rule-score-card"
    );

    // Gemini AI score

    const aiCard = createScoreCard(
        t("geminiDetection"),
        data.ai_used === true ? data.ai_score : null,
        data.ai_used === true
            ? t("contextualAnalysis")
            : t("aiNotPerformed"),
        "ai-score-card"
    );

    scoreGrid.appendChild(ruleCard);
    scoreGrid.appendChild(aiCard);

    container.appendChild(scoreGrid);


    // ========================================
    // DETECTION MODE INFORMATION
    // ========================================

    const modeBox = createElement(
        "div",
        "detection-mode-box"
    );

    let modeTitle;
    let modeDescription;

    if (data.ai_used === true) {

        modeTitle = t("hybridMode");

        modeDescription =
            t("hybridDescription") + " " +
            (data.model || "Google Gemini");

    } else if (data.ai_note) {

        modeTitle = t("fallbackMode");

        modeDescription =
            t("fallbackDescription");

        modeBox.classList.add("fallback-mode");

    } else {

        modeTitle = t("privacyMode");

        modeDescription =
            t("privacyDescription");

    }

    modeBox.appendChild(
        createElement(
            "h4",
            "detection-mode-title",
            modeTitle
        )
    );

    modeBox.appendChild(
        createElement(
            "p",
            "detection-mode-description",
            modeDescription
        )
    );

    container.appendChild(modeBox);

}


// ========================================
// REUSABLE SCORE CARD FUNCTION
// ========================================

function createScoreCard(title, score, description, className) {

    const card = createElement(
        "div",
        "detection-score-card " + className
    );

    const validScore =
        Number.isInteger(score) &&
        score >= 0 &&
        score <= 100;

    const scoreText = validScore
        ? score + "/100"
        : "N/A";

    card.appendChild(
        createElement(
            "h4",
            "detection-score-title",
            title
        )
    );

    card.appendChild(
        createElement(
            "div",
            "individual-score-value",
            scoreText
        )
    );

    // Progress bar

    if (validScore) {

        const progressTrack = createElement(
            "div",
            "score-progress-track"
        );

        const progressFill = createElement(
            "div",
            "score-progress-fill"
        );

        progressFill.style.width = score + "%";

        progressTrack.appendChild(progressFill);

        card.appendChild(progressTrack);

    }

    card.appendChild(
        createElement(
            "p",
            "detection-score-description",
            description
        )
    );

    return card;

}

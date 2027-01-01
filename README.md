
# 🛡️ ScamSathi AI

### Recognize Manipulation. Pause. Reach Someone You Trust.

An AI-powered multilingual scam detection and trusted contact
intervention system designed to help users recognize psychological
manipulation before making potentially harmful financial decisions.

## Hackathon Details

- Event: OpenVerse '26
- Team Name: Innovate X
- Institution: Garden City University
- Team Leader: Sagar C
- Team Member: A Tharun

## 1. Problem Statement

Digital scams increasingly exploit psychological manipulation,
fear, urgency, authority impersonation and emotional pressure.

Traditional scam detection systems often focus on suspicious
links, phone numbers and technical indicators rather than the
manipulative language used during conversations.

Victims may make harmful financial decisions before independently
verifying the identity or intentions of the sender.

## 2. Proposed Solution

ScamSathi AI analyses suspicious conversations using a hybrid
detection engine that combines Python-based detection rules
with Google Gemini AI.

The system identifies manipulation techniques, highlights
supporting evidence, generates a risk score and provides
appropriate safety recommendations.

For high-risk conversations, users can initiate a consent-based
simulated safety intervention involving a trusted contact.

## 3. Key Features

- Hybrid AI and rule-based scam detection
- English, Hindi and Kannada language support
- Code-mixed conversation detection
- Psychological manipulation identification
- Risk scoring from 0 to 100
- Evidence highlighting
- Context-aware conversation analysis
- Offline rule-based fallback
- Explicit consent for external AI processing
- Trusted contact management
- Consent-based contact invitations
- Simulated two-way safety alerts
- SQLite database persistence
- Emergency cybercrime reporting guidance
- Responsive dark-themed user interface

## 4. Manipulation Techniques

The detection engine identifies warning indicators associated with:

1. Urgency and time pressure
2. Fear and threats
3. Authority impersonation
4. Secrecy and isolation
5. Financial demands
6. Sensitive information requests
7. Suspicious rewards

## 5. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, Flask |
| Artificial Intelligence | Google Gemini API |
| Rule-Based Detection | Python, Regular Expressions |
| Database | SQLite |
| API Communication | REST API, JSON |
| Configuration | python-dotenv |
| Testing | Python, unittest.mock |
| Development Environment | Visual Studio Code |
| Version Control | Git |

## 6. System Architecture

    User Interface
          |
          v
    Flask REST API
          |
          v
    Hybrid Detection Engine
          |
          +----> Local Detection Rules
          |
          +----> Gemini AI (Optional)
          |
          v
    Risk Score and Evidence
          |
          v
    Safety Recommendations
          |
          v
    Trusted Contact Intervention
          |
          v
    SQLite Database

## 7. Risk Classification

| Risk Score | Risk Level |
|---|---|
| 0-24 | Low |
| 25-59 | Medium |
| 60-100 | High |

Risk scores are heuristic warning indicators and do not
represent statistically calibrated probabilities of fraud.

A low-risk result does not guarantee that a conversation is safe.

## 8. Project Structure

    ScamSathi-AI/
    |
    |-- app.py
    |-- config.py
    |-- requirements.txt
    |-- README.md
    |-- .env.example
    |-- .gitignore
    |
    |-- services/
    |   |-- __init__.py
    |   |-- detection.py
    |   |-- ai_service.py
    |   |-- hybrid_service.py
    |   |-- multilingual_rules.py
    |   |-- translations.py
    |   |-- trusted_contact.py
    |   |-- invitation.py
    |   |-- safety_alert.py
    |   |-- notification.py
    |
    |-- database/
    |   |-- db.py
    |
    |-- templates/
    |   |-- index.html
    |   |-- trusted_contacts.html
    |   |-- invitation.html
    |   |-- safety_alert.html
    |
    |-- static/
    |   |-- css/
    |   |-- js/
    |   |-- images/
    |
    |-- tests/
        |-- test_detection.py
        |-- test_hybrid.py
        |-- test_advanced.py
        |-- test_fallback.py
        |-- test_unseen.py

## 9. Installation and Execution

### Prerequisites

- Python 3.12 recommended
- pip
- Git (for cloning the repository)
- Google Gemini API key (optional)
- Internet connection for external AI analysis

### Step 1: Open the project directory

    cd ScamSathi-AI

### Step 2: Create a virtual environment

    python -m venv venv

### Step 3: Activate the virtual environment

Windows Command Prompt:

    venv\Scripts\activate

Linux or macOS:

    source venv/bin/activate

### Step 4: Install dependencies

    python -m pip install -r requirements.txt

### Step 5: Configure environment variables

Create a .env file using .env.example as a template.

    FLASK_DEBUG=0
    SECRET_KEY=
    GEMINI_API_KEY=your_api_key_here
    GEMINI_MODEL=gemini-3.5-flash-lite

Generate a private secret key if required by the application.

The Gemini API key may be left empty when using local
rule-based detection.

Never upload the actual .env file to a public repository.

### Step 6: Start the application

    python app.py

### Step 7: Open the application

    http://127.0.0.1:5000/

The SQLite database is initialized automatically.

## 10. How to Use

1. Open the ScamSathi AI dashboard.
2. Select the preferred language.
3. Enter a suspicious conversation.
4. Optionally consent to Gemini AI processing.
5. Click the analysis button.
6. Review the risk score and detected manipulation techniques.
7. Examine the highlighted evidence.
8. Follow the recommended safety precautions.
9. For high-risk results, optionally initiate a simulated
   trusted contact safety alert.

## 11. Trusted Contact Intervention

The prototype demonstrates a consent-based two-way
intervention workflow:

1. Register a fictional trusted contact.
2. Generate a demonstration invitation link.
3. Open the invitation and accept it.
4. Analyse a high-risk conversation.
5. Select the eligible trusted contact.
6. Provide explicit consent for the safety alert.
7. Generate and open the demonstration recipient link.
8. Submit a predefined safety response.
9. View the response on the original dashboard.

The current prototype simulates notification delivery through
local links. It does not send real SMS messages or independently
verify the recipient's identity.

## 12. Database Design

The application uses four SQLite tables:

| Table | Purpose |
|---|---|
| trusted_contacts | Stores registered contact information |
| contact_invitations | Manages invitation tokens and consent responses |
| safety_alerts | Stores simulated high-risk safety alerts |
| alert_responses | Stores trusted contact safety responses |

Invitation and alert tokens are stored as hashes.

Raw conversation text is not stored in the safety alert records.

## 13. Testing and Evaluation

The prototype was evaluated using fictional conversations
representing suspicious and legitimate scenarios.

### Development Regression Results

| Evaluation | Cases | Accuracy |
|---|---:|---:|
| Original local regression | 18 | 100% |
| Original hybrid evaluation | 18 | 100% |
| Initial advanced evaluation | 6 | 50% |
| Context-aware upgrade | 6 | 83.33% |
| Updated offline fallback | 6 | 100% |

The regression cases were used during development and are
not independent measures of real-world accuracy.

### Final Unseen Evaluation

| Metric | Local | Hybrid |
|---|---:|---:|
| Accuracy | 50% | 75% |
| Precision | 50% | 66.67% |
| Recall | 50% | 100% |
| F1 Score | 50% | 80% |
| True Positives | 2 | 4 |
| True Negatives | 2 | 2 |
| False Positives | 2 | 2 |
| False Negatives | 2 | 0 |

The unseen evaluation consisted of eight fictional conversations:
four suspicious and four legitimate.

Hybrid detection improved accuracy by 25 percentage points
compared with local detection in this small evaluation.

Gemini analysis succeeded in four cases, while the remaining
four used local fallback.

These results do not establish real-world detection accuracy.

### Local Response Time

Average response time in the latest 18-case local regression
evaluation: 2.45 milliseconds.

### Functional Testing

All 14 final manual functionality checks were reported as passed,
including multilingual analysis, consent controls, trusted contact
management, simulated safety intervention and database persistence.

### Running the Tests

    python tests/test_detection.py
    python tests/test_fallback.py
    python tests/test_hybrid.py
    python tests/test_advanced.py
    python tests/test_unseen.py

The hybrid, advanced and unseen evaluations may require Gemini
API access. Their results can vary depending on model responses
and API availability.

## 14. Privacy and Security

- Explicit consent before external AI processing.
- Local analysis available without external AI.
- Parameterized SQLite queries.
- Hashed invitation and safety alert tokens.
- Time-limited invitation and alert links.
- Explicit consent before safety alert creation.
- Confidential configuration excluded through .gitignore.
- Local database excluded from version control.

The prototype is designed for local demonstration using
fictional contact details and conversations.

Production authentication, authorization and additional
security hardening are required before public deployment.

## 15. Limitations

- Detection scores are heuristic indicators.
- Legitimate conversations may trigger false warnings.
- Some scam conversations may remain undetected.
- Gemini API availability can be intermittent.
- Offline rules have limited contextual understanding.
- Trusted contact notifications are currently simulated.
- Contact identity verification is not implemented.
- Alert risk scores are not independently verified server-side.
- Evaluation uses a small fictional dataset.
- No controlled human intervention study has been completed.

## 16. Future Enhancements

- Real SMS and messaging service integration
- Verified trusted contact registration
- Secure user authentication and authorization
- Server-side validation of safety alert risk scores
- OCR-based screenshot analysis
- Additional regional language support
- Larger independent evaluation datasets
- Consent-based human intervention studies
- Improved context-aware offline detection
- Secure mobile application integration

## 17. Emergency Guidance

If you suspect financial cyber fraud in India:

- Stop suspicious transactions.
- Do not disclose OTPs, passwords or banking credentials.
- Contact your bank through official channels.
- Call the national cybercrime helpline: 1930.
- Report cybercrime at https://cybercrime.gov.in/

## 18. Disclaimer

ScamSathi AI is an educational hackathon prototype.

It provides advisory warnings and does not guarantee scam
prevention, financial protection or fraud detection accuracy.

It is not a replacement for banks, law enforcement agencies
or professional cybersecurity assistance.

## 19. Conclusion

ScamSathi AI demonstrates how multilingual psychological
manipulation detection, optional artificial intelligence
and consent-based trusted contact intervention can support
safer decision-making during suspicious conversations.

---

Developed by Team Innovate X

Garden City University | OpenVerse '26

Recognize Manipulation. Pause. Reach Someone You Trust.

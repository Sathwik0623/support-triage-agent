"""
corpus.py — Structured support knowledge base for three domains:
  • HackerRank
  • Claude (Anthropic)
  • Visa

Each entry has:
  - domain: str          (hackerrank | claude | visa)
  - section: str         (human-readable section name)
  - keywords: list[str]  (terms used by the retrieval layer)
  - content: str         (the actual support text returned to users)
"""

CORPUS = [
    # =========================================================================
    #  HACKERRANK
    # =========================================================================
    {
        "domain": "hackerrank",
        "section": "Assessment Access Issues",
        "keywords": [
            "assessment", "test", "access", "link", "expired", "invitation",
            "invite", "cannot access", "open", "start", "begin", "login",
            "sign in", "join", "code test", "coding test", "unable to access",
        ],
        "content": (
            "If you are unable to access a HackerRank assessment, please try "
            "the following steps:\n"
            "1. Ensure the assessment link has not expired. Assessment links "
            "typically have a validity period set by the employer.\n"
            "2. Clear your browser cache and cookies, then try again.\n"
            "3. Use a supported browser (latest Chrome or Firefox recommended).\n"
            "4. Disable any browser extensions that may interfere with the test.\n"
            "5. If the issue persists, contact the recruiter or employer who "
            "sent the invitation to request a new link."
        ),
    },
    {
        "domain": "hackerrank",
        "section": "Test Submission Errors",
        "keywords": [
            "submit", "submission", "error", "failed", "not submitted",
            "timeout", "timed out", "crash", "freeze", "lost", "progress",
            "code lost", "answer lost", "save", "not saved", "auto save",
        ],
        "content": (
            "If your HackerRank test submission failed or your progress was "
            "lost, please note:\n"
            "1. HackerRank auto-saves code periodically, but a stable internet "
            "connection is required.\n"
            "2. If you experienced a timeout, the test may have been submitted "
            "automatically with whatever code was last saved.\n"
            "3. Contact your recruiter to check if a re-attempt can be granted.\n"
            "4. For technical errors during submission, include the error "
            "message and browser console logs when reporting the issue."
        ),
    },
    {
        "domain": "hackerrank",
        "section": "Proctoring and Plagiarism",
        "keywords": [
            "proctoring", "proctor", "webcam", "camera", "plagiarism",
            "cheating", "copy", "tab switch", "tab switching", "flagged",
            "violation", "integrity", "screenshot", "screen recording",
        ],
        "content": (
            "HackerRank assessments may include proctoring features:\n"
            "1. Webcam proctoring records your video during the test.\n"
            "2. Tab-switch detection flags if you navigate away from the test.\n"
            "3. Plagiarism detection compares submissions against other "
            "candidates and known sources.\n"
            "4. If you believe you were wrongly flagged, contact the employer "
            "directly — HackerRank provides data to the employer but does not "
            "make final hiring decisions.\n"
            "5. Ensure you have a working webcam and microphone before "
            "starting a proctored test."
        ),
    },
    {
        "domain": "hackerrank",
        "section": "Account and Profile",
        "keywords": [
            "account", "profile", "password", "reset", "email", "change email",
            "delete account", "deactivate", "username", "settings", "two factor",
            "2fa", "mfa", "locked out", "locked", "recover",
        ],
        "content": (
            "For HackerRank account issues:\n"
            "1. To reset your password, use the 'Forgot Password' link on the "
            "login page.\n"
            "2. To change your email, go to Settings > Account and update it.\n"
            "3. To delete your account, go to Settings > Account > Delete "
            "Account. This action is irreversible.\n"
            "4. If you are locked out due to 2FA, contact HackerRank support "
            "with your registered email for account recovery."
        ),
    },
    {
        "domain": "hackerrank",
        "section": "HackerRank for Work (Employer)",
        "keywords": [
            "employer", "company", "hiring", "plan", "subscription",
            "enterprise", "team", "questions", "library", "create test",
            "custom test", "candidate", "report", "analytics", "dashboard",
            "role", "roles", "ats", "integration", "greenhouse", "lever",
        ],
        "content": (
            "For HackerRank for Work (employer-side) queries:\n"
            "1. You can create custom assessments from the Questions Library "
            "or by writing your own questions.\n"
            "2. Candidate reports include score breakdowns, code playback, "
            "and proctoring data.\n"
            "3. ATS integrations (Greenhouse, Lever, etc.) can be configured "
            "under Settings > Integrations.\n"
            "4. For plan upgrades or billing inquiries, contact your HackerRank "
            "account manager or visit the Billing section."
        ),
    },
    {
        "domain": "hackerrank",
        "section": "Billing and Subscription (HackerRank)",
        "keywords": [
            "billing", "invoice", "charge", "payment", "subscription",
            "cancel", "refund", "plan", "pricing", "upgrade", "downgrade",
            "receipt", "credit card", "card",
        ],
        "content": (
            "For HackerRank billing and subscription issues:\n"
            "1. You can view and download invoices from Settings > Billing.\n"
            "2. To cancel a subscription, navigate to Settings > Billing > "
            "Cancel Plan.\n"
            "3. Refund requests are reviewed on a case-by-case basis. Contact "
            "HackerRank support with your invoice number.\n"
            "4. If you see an unexpected charge, verify that auto-renewal is "
            "not enabled on your account."
        ),
    },

    # =========================================================================
    #  CLAUDE (Anthropic)
    # =========================================================================
    {
        "domain": "claude",
        "section": "API Key and Authentication",
        "keywords": [
            "api", "key", "api key", "authentication", "auth", "token",
            "bearer", "unauthorized", "401", "forbidden", "403", "access",
            "credentials", "secret", "rotate", "revoke",
        ],
        "content": (
            "For Claude API authentication issues:\n"
            "1. API keys can be generated and managed at console.anthropic.com.\n"
            "2. Include your API key in the 'x-api-key' header for all requests.\n"
            "3. If you receive a 401 error, verify that your API key is correct "
            "and has not been revoked.\n"
            "4. Rotate your API keys regularly for security. Old keys can be "
            "revoked from the console.\n"
            "5. Never expose API keys in client-side code or public repositories."
        ),
    },
    {
        "domain": "claude",
        "section": "Rate Limits and Usage",
        "keywords": [
            "rate limit", "rate", "limit", "throttle", "429", "too many",
            "quota", "usage", "tokens", "context", "window", "max tokens",
            "input tokens", "output tokens", "tier", "capacity",
        ],
        "content": (
            "For Claude API rate limit and usage issues:\n"
            "1. Rate limits depend on your usage tier. Check your current tier "
            "at console.anthropic.com.\n"
            "2. A 429 status code means you have exceeded your rate limit. "
            "Implement exponential backoff in your retry logic.\n"
            "3. Claude models have context window limits (e.g. 200K tokens for "
            "Claude 3). Plan your input accordingly.\n"
            "4. Monitor your token usage via the Usage dashboard to avoid "
            "unexpected bills."
        ),
    },
    {
        "domain": "claude",
        "section": "Model Behavior and Output Quality",
        "keywords": [
            "hallucination", "wrong", "incorrect", "inaccurate", "quality",
            "response", "output", "answer", "behavior", "behaviour", "prompt",
            "system prompt", "instruction", "follow", "not following",
            "temperature", "deterministic", "consistent", "refusal", "refuse",
        ],
        "content": (
            "For Claude model behavior and output quality:\n"
            "1. Use clear, specific system prompts to guide Claude's behavior.\n"
            "2. Set temperature to 0 for more deterministic outputs.\n"
            "3. If Claude refuses a request, review Anthropic's usage policy — "
            "certain content categories are restricted.\n"
            "4. For complex tasks, break prompts into smaller steps.\n"
            "5. If Claude produces inaccurate information, provide more context "
            "and use the system prompt to instruct fact-checking."
        ),
    },
    {
        "domain": "claude",
        "section": "Billing and Pricing (Claude)",
        "keywords": [
            "billing", "price", "pricing", "cost", "charge", "invoice",
            "payment", "credits", "prepaid", "postpaid", "card", "credit card",
            "subscription", "free tier", "pay", "expensive", "refund",
        ],
        "content": (
            "For Claude billing and pricing inquiries:\n"
            "1. Claude API is billed per token (input + output). Pricing "
            "varies by model (e.g. Claude 3 Opus vs Sonnet vs Haiku).\n"
            "2. Check current pricing at anthropic.com/pricing.\n"
            "3. Set spending limits in the console to prevent unexpected charges.\n"
            "4. For refund requests or billing disputes, contact Anthropic "
            "support with your organization ID and invoice details.\n"
            "5. Free tier credits may be available for new accounts."
        ),
    },
    {
        "domain": "claude",
        "section": "Bedrock and Vertex Integration",
        "keywords": [
            "bedrock", "aws", "amazon", "vertex", "gcp", "google cloud",
            "integration", "deploy", "deployment", "cloud", "endpoint",
            "provision", "provisioned", "throughput",
        ],
        "content": (
            "For Claude on AWS Bedrock or Google Vertex AI:\n"
            "1. Claude models are available through AWS Bedrock and Google "
            "Cloud Vertex AI.\n"
            "2. For Bedrock: Enable the Claude model in your AWS region, then "
            "use the Bedrock API with your AWS credentials.\n"
            "3. For Vertex AI: Access Claude through the Vertex AI Model "
            "Garden.\n"
            "4. Billing for Bedrock/Vertex usage goes through your cloud "
            "provider, not Anthropic directly.\n"
            "5. For provisioned throughput or enterprise agreements, contact "
            "Anthropic sales."
        ),
    },
    {
        "domain": "claude",
        "section": "Account and Organization",
        "keywords": [
            "account", "organization", "org", "team", "member", "invite",
            "role", "admin", "owner", "permissions", "delete", "settings",
            "workspace", "console",
        ],
        "content": (
            "For Claude account and organization management:\n"
            "1. Organizations can be managed at console.anthropic.com.\n"
            "2. Admins can invite team members and assign roles (Admin, "
            "Developer, Billing).\n"
            "3. To transfer ownership, the current owner must assign the Owner "
            "role to another member.\n"
            "4. To delete an organization, contact Anthropic support — this "
            "action cannot be undone."
        ),
    },
    {
        "domain": "claude",
        "section": "Safety and Content Policy",
        "keywords": [
            "safety", "policy", "content", "harmful", "abuse", "misuse",
            "terms", "violation", "banned", "suspended", "blocked", "filter",
            "moderation", "acceptable use", "guidelines",
        ],
        "content": (
            "Regarding Claude's safety and content policy:\n"
            "1. Claude is designed to refuse harmful, illegal, or unethical "
            "requests.\n"
            "2. Anthropic's Acceptable Use Policy prohibits generating "
            "content that promotes violence, harassment, or illegal activities.\n"
            "3. If your account has been suspended, review the terms of service "
            "and contact Anthropic support for clarification.\n"
            "4. For content moderation use cases, Claude can be fine-tuned to "
            "flag inappropriate content."
        ),
    },

    # =========================================================================
    #  VISA
    # =========================================================================
    {
        "domain": "visa",
        "section": "Card Activation and Setup",
        "keywords": [
            "activate", "activation", "new card", "setup", "pin", "set pin",
            "chip", "contactless", "tap", "nfc", "apple pay", "google pay",
            "digital wallet", "virtual card",
        ],
        "content": (
            "For Visa card activation and setup:\n"
            "1. Activate your new Visa card by calling the number on the "
            "sticker or through your bank's app/website.\n"
            "2. Set your PIN at an ATM or through your bank's mobile app.\n"
            "3. To add your card to a digital wallet (Apple Pay, Google Pay), "
            "open the wallet app and follow the instructions to add a card.\n"
            "4. Contactless payments are supported if your card has the "
            "contactless symbol (four curved lines)."
        ),
    },
    {
        "domain": "visa",
        "section": "Transaction Disputes and Chargebacks",
        "keywords": [
            "dispute", "chargeback", "unauthorized", "transaction",
            "fraudulent", "charge", "merchant", "refund", "wrong amount",
            "double charge", "duplicate", "overcharged", "not received",
            "goods not received", "services not provided",
        ],
        "content": (
            "For Visa transaction disputes and chargebacks:\n"
            "1. Contact your issuing bank immediately to report the disputed "
            "transaction.\n"
            "2. Under Visa's Zero Liability Policy, you are not held "
            "responsible for unauthorized transactions made with your card.\n"
            "3. Your bank will investigate and may issue a provisional credit "
            "while the dispute is resolved.\n"
            "4. Keep records of receipts, correspondence, and any evidence "
            "related to the dispute.\n"
            "5. Disputes typically must be filed within 60 days of the "
            "statement date."
        ),
    },
    {
        "domain": "visa",
        "section": "Fraud and Security",
        "keywords": [
            "fraud", "stolen", "lost", "identity theft", "skimming",
            "phishing", "scam", "suspicious", "compromised", "breach",
            "security", "freeze", "block", "lock", "report",
        ],
        "content": (
            "For Visa fraud and security concerns:\n"
            "1. If your card is lost or stolen, contact your issuing bank "
            "immediately to block the card.\n"
            "2. Report fraud at visa.com/security or call Visa Global "
            "Customer Assistance.\n"
            "3. Enable transaction alerts through your bank's app to monitor "
            "activity in real-time.\n"
            "4. Visa uses advanced AI-based fraud detection (Visa Advanced "
            "Authorization) to flag suspicious transactions.\n"
            "5. If you suspect identity theft, file a report with your local "
            "law enforcement and the relevant credit bureaus."
        ),
    },
    {
        "domain": "visa",
        "section": "International and Travel",
        "keywords": [
            "travel", "international", "abroad", "foreign", "currency",
            "exchange", "conversion", "fee", "travel notice", "atm",
            "withdrawal", "overseas", "cross border", "declined abroad",
        ],
        "content": (
            "For Visa international and travel-related issues:\n"
            "1. Notify your bank before traveling internationally to prevent "
            "your card from being blocked.\n"
            "2. Visa cards are accepted in over 200 countries at locations "
            "displaying the Visa logo.\n"
            "3. Foreign transaction fees may apply — check with your issuing "
            "bank for details.\n"
            "4. Currency conversion is handled by Visa's exchange rate, which "
            "can be checked at visa.com/exchangerates.\n"
            "5. For ATM withdrawals abroad, look for ATMs with the Visa or "
            "Plus logo."
        ),
    },
    {
        "domain": "visa",
        "section": "Billing and Payments (Visa)",
        "keywords": [
            "billing", "payment", "statement", "balance", "due date",
            "minimum payment", "interest", "apr", "late fee", "autopay",
            "auto pay", "direct debit", "pay bill", "credit limit",
        ],
        "content": (
            "For Visa billing and payment inquiries:\n"
            "1. Your billing statement is generated monthly by your issuing "
            "bank.\n"
            "2. Set up autopay through your bank to avoid missed payments.\n"
            "3. Minimum payment amounts and due dates are listed on your "
            "monthly statement.\n"
            "4. Late fees and interest charges are set by your issuing bank, "
            "not Visa directly.\n"
            "5. For billing disputes, contact your issuing bank's customer "
            "service."
        ),
    },
    {
        "domain": "visa",
        "section": "Rewards and Benefits",
        "keywords": [
            "rewards", "points", "cashback", "cash back", "miles",
            "benefits", "perks", "lounge", "insurance", "travel insurance",
            "purchase protection", "extended warranty", "concierge",
        ],
        "content": (
            "For Visa rewards and benefits:\n"
            "1. Rewards programs vary by card type and issuing bank.\n"
            "2. Visa Signature and Visa Infinite cards offer premium benefits "
            "including travel insurance, purchase protection, and concierge "
            "services.\n"
            "3. Redeem points through your issuing bank's rewards portal.\n"
            "4. Some cards offer bonus categories (e.g. 3x points on travel "
            "and dining).\n"
            "5. Check your card's benefits guide for a complete list of "
            "included perks."
        ),
    },
    {
        "domain": "visa",
        "section": "Declined Transactions",
        "keywords": [
            "declined", "decline", "rejected", "not working", "card not working",
            "unable to pay", "payment failed", "transaction failed",
            "insufficient", "limit", "blocked", "hold",
        ],
        "content": (
            "For Visa declined transaction issues:\n"
            "1. Common reasons for declines: insufficient funds, incorrect "
            "PIN, expired card, or security hold.\n"
            "2. Contact your issuing bank to check if a security hold has "
            "been placed on your account.\n"
            "3. Ensure your card details (number, expiry, CVV) are entered "
            "correctly for online transactions.\n"
            "4. If traveling, notify your bank to prevent location-based "
            "declines.\n"
            "5. For recurring payment failures, update your card details with "
            "the merchant."
        ),
    },

    # =========================================================================
    #  CROSS-DOMAIN: General / Fallback
    # =========================================================================
    {
        "domain": "general",
        "section": "Account Security Best Practices",
        "keywords": [
            "password", "security", "hack", "hacked", "compromised",
            "two factor", "2fa", "mfa", "phishing", "protect", "secure",
        ],
        "content": (
            "General account security best practices:\n"
            "1. Use a strong, unique password for every account.\n"
            "2. Enable two-factor authentication (2FA) wherever available.\n"
            "3. Be cautious of phishing emails — never click suspicious links.\n"
            "4. Regularly review your account activity for unauthorized access.\n"
            "5. If you suspect your account has been compromised, change your "
            "password immediately and contact support."
        ),
    },
    {
        "domain": "general",
        "section": "Contacting Support",
        "keywords": [
            "contact", "support", "help", "agent", "human", "representative",
            "phone", "email", "chat", "ticket", "escalate", "manager",
        ],
        "content": (
            "To contact support:\n"
            "1. For HackerRank: Visit support.hackerrank.com or email "
            "support@hackerrank.com.\n"
            "2. For Claude/Anthropic: Visit support.anthropic.com or email "
            "support@anthropic.com.\n"
            "3. For Visa: Call the number on the back of your card, or visit "
            "visa.com/support.\n"
            "4. For urgent issues (fraud, security breaches), use phone "
            "support for fastest response."
        ),
    },
]

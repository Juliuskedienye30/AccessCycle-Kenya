"""Build INUA AI's investor-plan PDF, DOCX, Excel model and chart pack."""

from __future__ import annotations

import math
import re
import textwrap
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table as PdfTable,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(__file__).resolve().parent
CHART_DIR = ROOT / "visualizations"
CHART_DIR.mkdir(parents=True, exist_ok=True)
GREEN = "#176B50"
TEAL = "#20A68A"
GOLD = "#F2B544"
BG = "#F6F9F7"
DARK = "#24352E"
BORDER = "#E5ECE7"
GREY = "#65756D"
WHITE = "#FFFFFF"
AS_OF = "10 December 2026"
PDF_FONT = "InuaDejaVu"
PDF_FONT_BOLD = "InuaDejaVu-Bold"
PDF_FONT_ITALIC = "InuaDejaVu-Oblique"
PDF_FONT_BOLD_ITALIC = "InuaDejaVu-BoldOblique"
PDF_FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont(PDF_FONT, str(PDF_FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont(PDF_FONT_BOLD, str(PDF_FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont(PDF_FONT_ITALIC, str(PDF_FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont(PDF_FONT_BOLD_ITALIC, str(PDF_FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFontFamily(PDF_FONT, normal=PDF_FONT, bold=PDF_FONT_BOLD, italic=PDF_FONT_ITALIC, boldItalic=PDF_FONT_BOLD_ITALIC)


SOURCES = [
    ("KNBS, 2019 Kenya Population and Housing Census, Volume IV: Distribution of Population by Socio-Economic Characteristics",
     "https://www.knbs.or.ke/reports/2019-kenya-population-and-housing-census-volume-iv-distribution-of-population-by-socio-economic-characteristics/",
     "National census; the cited disability count is a 2019 baseline and depends on census definitions."),
    ("World Health Organization, Disability fact sheet (1 December 2026)",
     "https://www.who.int/news-room/fact-sheets/detail/disability-and-health",
     "WHO estimates 1.3 billion people, or 16% of the global population, experience significant disability; this is a global estimate, not a Kenya market count."),
    ("World Bank, World Development Indicators, IT.NET.USER.ZS: Individuals using the Internet (% of population), Kenya",
     "https://api.worldbank.org/v2/country/KEN/indicator/IT.NET.USER.ZS?format=json&per_page=100",
     "The API reported 34.976% for 2024 and 22.669% for 2019; these are all-population estimates and are not disability-disaggregated."),
    ("World Wide Web Consortium, Web Content Accessibility Guidelines (WCAG) 2.2, W3C Recommendation (12 December 2024)",
     "https://www.w3.org/TR/WCAG22/",
     "Normative accessibility guidance; this plan does not claim that the current product conforms."),
    ("United Nations, Convention on the Rights of Persons with Disabilities",
     "https://www.un.org/development/desa/disabilities/convention-on-the-rights-of-persons-with-disabilities.html",
     "International rights framework; implementation duties depend on national law and context."),
    ("Kenya, Data Protection Act No. 24 of 2019",
     "https://kenyalaw.org/kl/fileadmin/pdfdownloads/Acts/DataProtectionActNo24of2019.pdf",
     "Primary legislation; obtain Kenyan counsel before launch and confirm current regulations and ODPC guidance."),
    ("Ajira Digital Programme, official programme website",
     "https://ajiradigital.go.ke/",
     "Public programme presence and digital-work focus; no partnership with INUA AI is confirmed."),
    ("BrighterMonday Kenya, official jobs platform",
     "https://www.brightermonday.co.ke/",
     "Public job-market alternative; listings and platform features can change."),
    ("Fuzu, official platform",
     "https://www.fuzu.com/",
     "Career and job platform alternative; feature comparison is directional and based on public positioning."),
    ("World Health Organization and UNICEF, Global report on assistive technology (2022)",
     "https://www.who.int/publications/i/item/9789240049451",
     "Global assistive-technology evidence; not a Kenyan addressable-market estimate."),
    ("Kenya Ministry of Information, Communications and the Digital Economy, Digital Skills",
     "https://ict.go.ke/digital-skills",
     "The Ministry describes foundational, intermediate and advanced digital skills; current strategy and implementation priorities should be confirmed with the Ministry."),
    ("International Labour Organization, Disability inclusion",
     "https://www.ilo.org/topics-and-sectors/disability-and-work",
     "International decent-work framework; not a Kenya employment-rate estimate."),
]


SECTIONS = [
    {
        "title": "Executive Summary",
        "paragraphs": [
            "INUA AI is a Kenya-origin inclusive digital empowerment platform joining digital-skills learning, employment preparation and small-business planning in one accessible web product. It is at MVP stage: the current build has learner, employer and administrator roles; personalized job matching; short lessons and a deeper modular curriculum; a truthful-by-design CV flow; interview practice; a six-question business planner; and a tool-using AI companion.",
            "The case for the venture is a practical gap between access to digital opportunity and the support needed to use it. Kenya's 2019 census recorded 918,270 persons with disabilities under its census definition [1]. The World Bank's 2024 estimate says 34.98% of Kenya's overall population used the internet [3]. Neither number is disability-disaggregated reach or willingness to pay. INUA therefore treats population figures as context, not proof of demand.",
            "The recommended model keeps learner access free and earns from institutional licensing, cohort delivery, employer inclusion services and sponsored programmes. Grants and impact capital are financing sources, not recurring product revenue. A bottom-up illustrative plan suggests a KES 35 million, 18-month pre-seed/pilot financing target, subject to founder salary, vendor quotes, partner discovery and a pilot budget being validated. This is not a valuation, a committed raise, or a claim of revenue.",
            "The product's differentiation is a connected journey with control safeguards: facts come from the user's profile or platform data; the model has no application-submit tool; an application needs user confirmation; employers are shown skills and match rather than accessibility preferences; and known AI failures are presented as unavailable rather than fabricated. These claims describe the code and demo flows reviewed for this plan, not independent certification.",
            "The opportunity is credible for a competitive pilot or accelerator, but not yet investment-ready at scale. There are no supplied paying-customer, user-research, disability-led usability, signed-partnership, or outcome data. Only 8 of 72 planned curriculum modules are complete by the content files; sign-language interpretation and the proposed talking doll are not implemented. Accessibility validation, PostgreSQL/Docker staging, security review, content review and paid-pilot evidence are priority gates."
        ],
        "bullets": [
            "Decision requested: authorize discovery and a partner-led pilot; raise KES 35m only after budget and partner validation.",
            "Investment thesis: free learner access funded by institutions and employers, with measurable progression from learning to opportunity.",
            "The strongest next proof point is not another feature: it is task success and repeat use with disabled learners and a paying delivery partner."
        ],
        "charts": ["overview", "three_pillars"],
    },
    {
        "title": "Company Background and Overview",
        "paragraphs": [
            "INUA means “lift up” in Kiswahili. The product identity is Learn. Work. Grow. The company is positioned as an inclusive-technology venture originating in Kenya, initially serving disabled and underserved people who want practical digital skills, employment pathways or micro-enterprise support.",
            "The current repository contains a Flask and SQLAlchemy backend, a React/Vite user interface, SQLite development support, PostgreSQL configuration, migrations, tests and Docker files. The app can run locally and exposes an API health route. This plan has not verified a production deployment, a PostgreSQL staging environment, a formal company registration, a named leadership team, or commercial contracts. These facts must be supplied by management before investor circulation.",
            "The business should begin as a focused service-plus-software pilot, not as a hardware company. The web platform is the current product; the INUA AI ACCESS COMPANION is a product family and roadmap, with distinct maturity labels below. Keep the three original pillars intact while building a shared identity, preference and progress layer."
        ],
        "bullets": [
            "Legal entity, ownership, founder biographies, intellectual-property ownership and cap table: not provided; diligence items, not assumed facts.",
            "Initial geography: Kenya; county and partner selection should follow disability-led discovery and connectivity testing.",
            "Expansion: East Africa only after Kenya pilot gates are met and country-by-country legal/content needs are assessed."
        ],
        "charts": ["value_proposition"],
    },
    {
        "title": "Vision, Mission and Core Values",
        "paragraphs": [
            "Vision: a digital economy where people can learn, work and build businesses without being forced to adapt to inaccessible systems.",
            "Mission: use responsible AI and accessible digital technologies to reduce practical barriers to education, livelihoods and entrepreneurship for persons with disabilities and underserved communities.",
            "Values are operational commitments, not slogans: agency before automation; accessibility by design and with disabled people; truth over persuasive invention; privacy and data minimization; fairness in opportunity; and evidence-led growth. These values should be reflected in product acceptance criteria, contracts and staff incentives."
        ],
        "bullets": [
            "Agency: the person reviews and confirms consequential actions.",
            "Truthfulness: distinguish verified facts, model suggestions and missing information.",
            "Inclusion: never use diagnosis or disability status to rank or reject candidates.",
            "Accountability: publish limits, resolve reports and measure unintended exclusion.",
            "Local relevance: co-design for Kenyan language, devices, connectivity and work contexts."
        ],
        "charts": ["pillars_value"],
    },
    {
        "title": "Problem Identification and Market Need",
        "paragraphs": [
            "The underlying problem is a chain of frictions, not a single missing app: difficult-to-read vacancies; inaccessible or high-bandwidth training; limited career support; long forms; uncertainty about required skills; and employers who may not know how to communicate accessible work conditions. Each friction can interrupt the journey from interest to income. Disability is diverse, and no one interface or assistive feature will solve every barrier.",
            "Evidence supports the scale of inclusion as a global and national issue, but it does not prove demand for this exact product. WHO estimates 1.3 billion people worldwide experience significant disability [2]. Kenya's census count of 918,270 is a 2019 baseline [1]. Kenya's internet-use estimate rose from 22.67% in 2019 to 34.98% in 2024 [3], while the measure is not specific to disabled people and does not capture affordability, quality, device sharing or accessibility.",
            "Commercial implication: do not target the whole census population through paid direct-to-consumer acquisition. Reach learners through trusted, funded cohorts and accessible partner channels; test mobile data costs and task completion; and design non-digital referral and support options for people who are not reliably online."
        ],
        "bullets": [
            "Validate the top three barriers through paid, consent-based co-design with people with different access needs.",
            "Measure the cost and time required to complete a learner task on a low-end phone and metered connection.",
            "Ask employers to commit a real accessible vacancy and a named hiring contact before scaling the job marketplace."
        ],
        "charts": ["internet_access", "journey"],
    },
    {
        "title": "Proposed Solution",
        "paragraphs": [
            "INUA connects three paths through one profile: Learn builds skills; Work maps a person to jobs, explains gaps and supports preparation; Grow turns business answers into a practical plan. Accessibility preferences are intended to alter how a person reads, listens, navigates and receives AI support, rather than asking for a diagnosis.",
            "The product should be sold as a guided pathway with human control, not as an autonomous placement engine. Job ranking is based on skills and job requirements, and explanations expose gaps. CV drafting is limited to user-provided facts. Employers are responsible for the truth of workplace accessibility claims; verification requires administrative review. The person decides whether to apply.",
            "A companion supports natural-language and voice input where supported, reads content aloud and can help users navigate. A human or partner remains available for complex, sensitive or high-stakes needs. The platform is not a substitute for sign-language interpreters, occupational therapy, professional career counselling or statutory employment services."
        ],
        "bullets": [
            "Learner: one goal → a skill path → a truthful CV → practice → confirmed application.",
            "Employer: describe an essential role → publish or request review → assess skills → explain decisions.",
            "Institution: sponsor a cohort → support onboarding → review anonymized, consented outcome metrics."
        ],
        "charts": ["customer_journey", "employment_enterprise"],
    },
    {
        "title": "Products and Services",
        "paragraphs": [
            "Digital Skills and Education includes short lessons plus a course/module/topic structure with notes, exercises, exams and verifiable completion certificates. At review, the six course files contained 72 planned modules, 8 complete modules and 64 outlined modules. A certificate is a platform record of completion, not an accredited qualification.",
            "Employment and Economic Opportunities includes matching, job explanation, CV fields, interview practice, application review and employer workflows. The product must source legitimate vacancies, explain verification status, protect applicant data and prevent disability-related filtering. Employer accessibility support can be sold as training and implementation, not as a guarantee of legal compliance.",
            "Entrepreneurship and Business Development includes a structured six-answer plan with unit cost, selling price, margin and a 30-day action sequence. Future services may add marketing templates, bookkeeping education and partner referrals, but no lending, investment, tax or legal advice is claimed."
        ],
        "bullets": [
            "AI ACCESS COMPANION — implemented: digital chat, browser-supported speech input, browser text-to-speech, preference-aware outputs and poster/image assistance when a compatible AI provider is configured.",
            "Developing: curriculum depth, evaluated accessibility, partner delivery and validated language quality.",
            "Proposed only: AI talking doll/hardware, sign-language interpretation and sign-to-text. Do not market these as available capabilities."
        ],
        "charts": ["feature_maturity", "companion_architecture"],
    },
    {
        "title": "AI Technology and Innovation Strategy",
        "paragraphs": [
            "The differentiator is constrained tool use over application data, not a free-form chatbot. The code defines 12 tools for reading profile, searching real jobs, explaining matches, recommending courses, saving explicitly supplied CV/business facts, evaluating interview answers, creating learning paths and selecting next steps. There is deliberately no tool to submit an application, decline a candidate or delete an account.",
            "Architecture uses an OpenAI-compatible provider interface with deterministic rules for known requests and explicit unavailable responses when a required model is absent. AI should be reserved for language work where it adds value; matching, authorization, consent and consequential state transitions remain deterministic and testable.",
            "Before scale, add per-feature data minimization, model/provider inventory, prompt/version logging without storing sensitive message bodies, output-quality evaluation, red-team tests, spend limits, provider failover and a user-accessible explanation of when AI is being used. Speech recognition is browser-dependent; language support must be tested with actual Kenyan accents and low-resource language speakers."
        ],
        "bullets": [
            "Keep retrieval grounded in approved records; cite the job/lesson the answer refers to.",
            "Reject model output that attempts to invent a user fact or claims it has applied on the user's behalf.",
            "Use offline/low-data fallback for core learning and career tasks; do not make AI availability a prerequisite for core flows."
        ],
        "charts": ["platform_architecture", "ai_learning"],
    },
    {
        "title": "Market Research and Industry Analysis",
        "paragraphs": [
            "The operating environment combines four domains: digital-skills provision, online recruitment, assistive technology and AI-enabled support. The Ministry of Information, Communications and the Digital Economy describes foundational, intermediate and advanced digital-skills priorities [11]. Ajira Digital is a public digital-work programme and BrighterMonday and Fuzu are visible job/career alternatives [7–9]. These are substitutes or potential referral partners, not confirmed INUA partners.",
            "Global evidence argues for assistive-technology access and inclusive service design, but must not be misrepresented as local demand. WHO/UNICEF's Global Report on Assistive Technology describes unmet need and system-level barriers globally [10]. The CRPD frames participation, accessibility and work as rights [5]. WCAG 2.2 is a useful technical baseline for web work, but the current product has not been independently assessed for conformance [4].",
            "A defensible market thesis is therefore: institutions already serve or seek to serve learners and jobseekers; accessible digital delivery can complement existing programmes; INUA may create value by connecting learning to real opportunities and reporting outcomes. Each proposition needs partner interviews, procurement discovery and a pilot."
        ],
        "bullets": [
            "Demand evidence to collect: number of reachable cohorts, learner activation, weekly retention, task success, employer vacancy supply, willingness to pay and renewal intent.",
            "Industry risks: fragmented public/private programmes, low trust, changing AI costs, insufficient accessible vacancies and digital exclusion.",
            "No third-party market-growth percentage is used in this plan because a comparable, independently validated segment estimate was not found."
        ],
        "charts": ["market_landscape", "market_opportunity"],
    },
    {
        "title": "Market Size: TAM, SAM and SOM",
        "paragraphs": [
            "TAM (beneficiary context, not paying customers): 918,270 persons with disabilities counted by KNBS in 2019 [1]. The count uses census definitions and is not a current, digitally reachable adult count. It excludes potential users in other underserved groups and should not be read as a revenue market.",
            "SAM (planning case): 25% of the KNBS baseline, or approximately 229,568 people. The 25% filter is an explicitly illustrative assumption for adult relevance, channel reach and near-term serviceability; there is no disability-disaggregated Kenyan internet-use series to substantiate it. The sensitivity range 15–35% is shown in the workbook.",
            "SOM (year-five planning target): 2,500 institutionally supported active learners, equal to about 1.1% of the 25% SAM assumption. It is a target, not actual users, committed enrolments or a sales forecast. No monetary TAM is asserted because willingness-to-pay and eligible procurement spend are unvalidated. Revenue is instead modelled from explicit contract counts and assumed prices."
        ],
        "bullets": [
            "Use the census baseline for social context; never equate a disability count with a customer list.",
            "Validate the SAM with county/TVET/OPD data under lawful, consent-based arrangements.",
            "Treat East Africa as a later expansion option, not included in the Kenya TAM or base-case revenue."
        ],
        "charts": ["tam_sam_som", "sam_sensitivity"],
    },
    {
        "title": "Target Customers and Customer Personas",
        "paragraphs": [
            "The learner is the user and beneficiary; the payer is normally an institution, employer, donor or public programme. Keep these roles explicit in product decisions and unit economics. Initial discovery should involve disabled learners, TVET/community educators, employers and organizations of persons with disabilities, with compensation for expertise and accessible consent.",
            "Primary learner personas are need-based rather than diagnosis-based: a learner who prefers read-aloud and shorter steps; a jobseeker who uses keyboard navigation and needs a truthful CV; a learner with intermittent data who needs small, resumable lessons; and a micro-entrepreneur who needs pricing and marketing structure. These are hypotheses for research, not demographic facts.",
            "Buyer personas include TVETs and NGOs seeking cohort-level outcomes; county or national programmes procuring inclusive digital-skills delivery; employers seeking a broader talent pipeline and practical accessibility support; and corporate/CSR sponsors funding free learner access. The sales cycle and procurement requirements differ by buyer."
        ],
        "bullets": [
            "Do not collect diagnoses by default. Ask only for functional preferences needed to deliver an accommodation.",
            "Do not infer disability category, income or job readiness from a user's preferences.",
            "Use a paid pilot agreement with service levels, data roles, safeguarding, outcomes and exit rights."
        ],
        "charts": ["customer_segments", "personas"],
    },
    {
        "title": "Competitor and Alternative Solutions Analysis",
        "paragraphs": [
            "INUA competes with user workarounds and established alternatives, not only similar AI apps. Ajira Digital provides a public pathway into digital work [7]. BrighterMonday offers searchable job opportunities [8]. Fuzu offers career and job services [9]. Training alternatives include TVET delivery, open learning platforms, employer academies and general online courses. Assistive technologies and human support are complements as well as alternatives.",
            "Public pages establish category presence, not a feature-by-feature independent audit. This plan does not claim that competitors lack accessibility, AI or inclusive hiring; it marks their public product scope as directional and recommends a live competitor test before publishing market-share or superiority claims.",
            "The strategic opening is integration: a learner's preference and progress inform a course recommendation; a course can address a job gap; the CV is grounded in supplied facts; employer decisions remain human. This joined-up experience is a hypothesis to test for task completion, not a defensibility claim by itself."
        ],
        "bullets": [
            "Run quarterly competitor walkthroughs with disabled participants and benchmark accessibility, trust, price, job quality and task time.",
            "Partner where a public programme already has reach; avoid duplicating government training without a clear complement.",
            "Build switching value through outcomes and trusted delivery, not lock-in of sensitive learner data."
        ],
        "charts": ["competitor_matrix", "differentiation"],
    },
    {
        "title": "Competitive Positioning and Unique Value Proposition",
        "paragraphs": [
            "Positioning: “INUA helps people learn, prepare for work or plan a small business in a way that fits their communication preferences—while keeping important decisions in their hands.” The strongest differentiators are preference-led adaptation, connected Learn–Work–Grow pathways and guardrails around CV facts and applications.",
            "Do not claim universal accessibility, fully autonomous inclusion, bias-free AI or guaranteed employment. Describe specific tested capabilities and state limits. Employer value is a more structured, skills-based way to describe a job and support candidate progression; learner value is fewer disconnected steps and more transparent recommendations.",
            "Moat at MVP is not proprietary AI. It may emerge from disabled-led service design, trusted partner distribution, localized accessible curriculum, reliable employer supply, longitudinal outcome measurement and operational quality. These assets take time, consent and repeated delivery to establish."
        ],
        "bullets": [
            "For learners: free access, clearer next steps, honest limits and review before submission.",
            "For institutions: cohort delivery, consented aggregate reporting and an integrated pathway.",
            "For employers: practical inclusion support and skill evidence without disability-based ranking."
        ],
        "charts": ["positioning", "value_chain"],
    },
    {
        "title": "Business Model and Revenue Generation",
        "paragraphs": [
            "Keep learner access free. The first recurring revenue hypothesis is an annual institution license and implementation/support bundle. Additional revenue can come from paid cohort delivery, employer accessibility and inclusive recruitment services, and sponsored programmes. Employers may pay for verified listings or onboarding support; jobseekers must not pay to access jobs, ranking or applications.",
            "Grants and impact investments can finance product development and evaluation, but should be separated from earned revenue. Avoid monetizing disability data, selling candidate profiles, or charging placement fees to vulnerable applicants. Any success fee should be assessed against fair recruitment and local employment law before use.",
            "The workbook models three fee types at illustrative prices: KES 600,000 per institution contract-year, KES 250,000 per employer service-year and KES 500,000 per cohort implementation. These are management assumptions, not market quotes or signed contracts. Test package scope, gross margin, procurement authority and renewal before making a pricing claim."
        ],
        "bullets": [
            "Year 1 expected case: 3 institutional contracts, 4 employer services and 2 cohorts; no signed pipeline is represented.",
            "Gross margin should include facilitation, support, accessible content updates, cloud/AI usage and partner delivery.",
            "Use annual contracts only after pilot outcomes and data-processing responsibilities are clear."
        ],
        "charts": ["business_model", "revenue_streams"],
    },
    {
        "title": "Marketing and Customer Acquisition Strategy",
        "paragraphs": [
            "Acquire learners through trusted organizations, not diagnosis-targeted advertising. Start with a small number of partner-led cohorts, accessible demos and referrals. Provide plain-language onboarding, a human contact, easy opt-out and a low-data path. Do not imply that sign-language interpretation is available.",
            "Acquire buyers through founder-led discovery: demonstrate one complete learner task, show safeguards, quantify delivery costs and propose a time-bounded paid pilot. Evidence assets should include task completion, retention, partner renewal intent and employer vacancy quality—not vanity registrations.",
            "Marketing language must distinguish current product from roadmap. Avoid “AI talking doll”, sign-language interpretation, guaranteed placements, “WCAG compliant”, “bias-free” and “works offline” until each capability has been implemented and verified."
        ],
        "bullets": [
            "Primary channels: OPDs and disability-led organizations, TVETs, community digital hubs, employer associations and public programmes; all are prospects until agreed.",
            "Funnel metrics: referral → consent → activation → meaningful task completion → return → learning/work/business outcome.",
            "Use accessible formats for outreach and compensate community reviewers."
        ],
        "charts": ["marketing_funnel", "acquisition_channels"],
    },
    {
        "title": "Partnership and Institutional Engagement Strategy",
        "paragraphs": [
            "Partnerships are the distribution and trust engine. Prioritize a disability-led design partner, a training delivery partner, an employer with real accessible roles, and a public/NGO buyer willing to fund a pilot. Ajira Digital and other existing programmes are possible ecosystem contacts; no relationship is confirmed.",
            "A memorandum of understanding is insufficient proof of commercial demand. A pilot agreement should specify cohort size, accessibility and safeguarding duties, payment, data-controller/processor roles, learner consent, support channels, outcomes, content ownership and termination rights.",
            "Avoid exclusivity during the learning phase. Partners must not be able to access sensitive preference data or use INUA assessments as a proxy diagnosis. Share only agreed aggregate data with small-cell suppression and a documented lawful basis."
        ],
        "bullets": [
            "Partner criteria: trusted access, disability-led governance, learner protection, measurable delivery and payment capacity.",
            "Decision gate: no pilot recruitment before partner safeguarding and data-protection review.",
            "Expansion gate: one completed Kenyan pilot with independently reviewed evidence before cross-border launch."
        ],
        "charts": ["partnership_ecosystem", "partner_pipeline"],
    },
    {
        "title": "Operations and Management Structure",
        "paragraphs": [
            "The operating model requires a small cross-functional team: product/engineering, inclusive design and user research, learning/content operations, partnerships/customer success, and privacy/security oversight. These are required roles, not named people; founder identity and qualifications were not supplied.",
            "At MVP stage, use a stage-gated plan. The product lead owns reliability and model boundaries; a disability-led advisory group reviews research, language and accessibility; a learning editor and subject experts own curriculum accuracy; partnerships owns employer and institution service levels; and an external privacy/security specialist reviews sensitive processing.",
            "A monthly operating review should cover incidents, AI spend, content accuracy, accessibility defects, consent/withdrawal, service uptime, cash runway, funnel outcomes and partner commitments. Freeze expansion if safety or accessibility defects remain unresolved."
        ],
        "bullets": [
            "Budget for paid participation by people with disabilities; lived expertise is professional work.",
            "Separate product access from assessment and moderation authority.",
            "Maintain a decision log for AI model changes, access controls and partner data requests."
        ],
        "charts": ["operating_model", "governance"],
    },
    {
        "title": "Technology Architecture and Development Roadmap",
        "paragraphs": [
            "Current stack: React/Vite frontend; Flask API; SQLAlchemy data layer; SQLite for development; PostgreSQL configured for production; Alembic migrations; optional OpenAI-compatible AI provider; Docker and Nginx deployment components. The architecture separates route, service, AI and UI concerns. The agent accesses registered tools over application records and cannot submit applications.",
            "Next 18 months should prioritize product reliability before novel hardware: accessible workflow fixes; migration and backup testing; privacy and security hardening; low-data/resumable content; provider usage controls; analytics that minimize personal data; and integrations needed by paid pilot partners.",
            "Regional expansion and hardware remain conditional. Add an AI talking doll only after an assistive-technology study, safeguarding assessment, battery/connectivity and total-cost-of-ownership model, repair plan and user testing. Sign-language services require Deaf-led governance, high-quality language resources, interpreter partnerships and consented evaluation."
        ],
        "bullets": [
            "Release gates: security review, restore test, accessibility evaluation, content review, pilot acceptance and a documented incident process.",
            "Current project verification is local only; production PostgreSQL, Docker deployment, dependency audit and external penetration test remain open.",
            "Track model/vendor portability so one provider cannot determine product viability."
        ],
        "charts": ["platform_architecture", "roadmap"],
    },
    {
        "title": "Accessibility, Privacy and Data Governance",
        "paragraphs": [
            "The app implements skip links, landmarks, labels, focus styling, preference controls, larger text/contrast modes, reduced scrolling, read-aloud and browser-dependent speech input. Several stored preferences have no visible effect today. The accessibility status document records no screen-reader testing, measured contrast audit, disabled-user testing, full Kiswahili interface, or sign-language support. Therefore this plan does not claim WCAG conformance.",
            "Use WCAG 2.2 as a testable baseline [4], but combine automated scans with keyboard, screen-reader, zoom/reflow, speech-input and disabled-user tests. Make user research accessible and compensated. Ask for functional preferences rather than diagnoses; explain browser speech processing and AI-provider data flows before consent.",
            "Kenya's Data Protection Act 2019 applies to personal-data processing [6]. Before paid pilots, map controller/processor roles, lawful basis, notices, retention, access/deletion, cross-border transfers, breach response and high-risk assessment needs with Kenyan counsel. Do not send sensitive information to a model unless necessary, disclosed and contractually protected."
        ],
        "bullets": [
            "Treat accessibility preferences, CV facts, job applications, voice inputs and uploaded posters as potentially sensitive.",
            "Keep employer views limited to necessary candidate information; never expose accessibility preferences.",
            "Set a retention schedule, access logs, subprocessors register, deletion SLA and breach playbook."
        ],
        "charts": ["accessibility_workflow", "privacy_lifecycle"],
    },
    {
        "title": "Social Impact and Impact Measurement",
        "paragraphs": [
            "Theory of change: if learners receive accessible, trusted instruction and transparent career/business support, and if employers and institutions remove operational barriers, then more participants may complete skills tasks, prepare applications and test business ideas. This is a hypothesis; impact must be measured against baseline and comparison where feasible.",
            "Do not report registrations as impact. Measure the quality and completion of meaningful tasks, learner agency, progression, and whether an opportunity or business action follows. Disaggregate only with informed consent, safe cell sizes and a clear reason. Include negative outcomes, drop-off and unmet needs.",
            "The first pilot should pre-register definitions and success thresholds with partners and disabled participants. A practical goal is to establish a baseline and test whether at least 70% of consented participants can complete a chosen core task without staff intervention; this is a proposed pilot threshold, not an achieved result or external benchmark."
        ],
        "bullets": [
            "Outputs: cohorts served, accessible lessons reviewed, jobs with verified accessibility details, employer staff trained.",
            "Outcomes: task success, module completion, interview practice completion, applications prepared, interviews obtained, job outcomes and business experiments completed.",
            "Safeguards: satisfaction, perceived agency, complaints, accessibility defects and privacy incidents."
        ],
        "charts": ["theory_of_change", "impact_dashboard"],
    },
    {
        "title": "SWOT Analysis",
        "paragraphs": [
            "The SWOT is an internal planning assessment based on the code and documents reviewed, not a market survey. Strengths include an integrated journey, a working MVP, explicit user control and a clear free-learner/funded-delivery model. Weaknesses include incomplete curriculum, unvalidated buyer demand, accessibility gaps and dependence on an online provider for some features.",
            "Opportunities include partnering with existing skills and employment programmes, accessible cohort delivery, employer training and locally adapted AI. Threats include low connectivity, distrust, poor job supply, uneven AI outputs, regulatory obligations, grant dependence, incumbent platforms expanding inclusion features and reputational harm from overclaiming."
        ],
        "bullets": [
            "Use strengths to run a narrow pilot rather than broaden product scope.",
            "Address weaknesses before claiming scale: content quality, accessibility evidence, recurring contracts and operational maturity.",
            "Treat partners and incumbents as potential channels as well as competitors."
        ],
        "charts": ["swot"],
    },
    {
        "title": "Risk Assessment and Mitigation",
        "paragraphs": [
            "Highest risks are harm through inaccessible design, fabricated or biased AI guidance, exposure of personal data, unverified vacancies, inadequate safeguarding, insufficient revenue and an inability to serve people with limited connectivity. The initial ratings in the risk heatmap are management judgments (likelihood and impact 1–5), not statistical estimates.",
            "Mitigation should be owned and tested: human confirmation for applications; no model tool for consequential hiring decisions; verified source data; least-privilege employer access; privacy impact assessment; response and escalation; disability-led usability testing; transparent model/provider status; and staged spend with stop/go gates.",
            "Operational risks remain material: rate limits are process-local, tokens are stored in browser localStorage, no independent security audit or dependency audit has been completed, and production backup/restore is not configured in the reviewed docs. These gaps should be addressed before real-user or sensitive-data pilots."
        ],
        "bullets": [
            "Red-line incident: suspected unauthorized disclosure, discriminatory outcome, false vacancy or unsafe advice pauses affected feature pending review.",
            "Quarterly review: risk owner, evidence, residual risk, action date and board/steering decision.",
            "Do not use AI to infer disability, predict employability or make final recruitment decisions."
        ],
        "charts": ["risk_heatmap", "risk_register"],
    },
    {
        "title": "Financial Plan and Projections",
        "paragraphs": [
            "The workbook is a driver-based planning model in KES. It uses three unvalidated fee assumptions and scenario-specific counts of institution contracts, employer service agreements and cohort implementations. It excludes learner fees, grants from recurring revenue, tax, debt, foreign exchange, VAT and any confirmed bookings. Every figure is an assumption, not historical performance.",
            "Expected case revenue rises from KES 3.8m in Year 1 to KES 38.0m in Year 5, while operating costs rise from KES 24.09m to approximately KES 37.91m. The expected case approaches operating break-even in Year 5. Conservative does not break even within five years; accelerated case reaches operating break-even around Year 4. These outputs are highly sensitive to sales cycle, contract value, renewals, staffing and delivery cost.",
            "Use the workbook as a conversation tool, not a forecast to present without refinement. Replace assumed fee levels with buyer interviews and written pilot offers; replace headcount and vendor assumptions with quotes; and update monthly cash flow before a raise."
        ],
        "tables": [[
            ["Expected case (KES millions)", "Y1", "Y2", "Y3", "Y4", "Y5"],
            ["Revenue", "3.8", "7.6", "14.95", "24.25", "38.0"],
            ["Operating cost", "24.09", "26.98", "30.22", "33.84", "37.91"],
            ["Operating result", "-20.29", "-19.38", "-15.27", "-9.59", "0.09"],
        ]],
        "charts": ["revenue_projection", "scenario_financials", "break_even"],
    },
    {
        "title": "Funding Requirements and Allocation",
        "paragraphs": [
            "Recommended planning target: KES 35 million for an 18-month Kenya pilot and product-hardening period. The target is derived from approximately KES 24.09m Year 1 operating cost, a half-year of Year 2 cost, KES 1.4m initial equipment/capex, forecast expected-case receipts over 18 months of KES 7.6m and a contingency/reserve. This is a planning recommendation, not a confirmed need or commitment.",
            "Suggested financing mix: catalytic grant or challenge funding for accessibility research and curriculum; impact equity or patient capital for product and operating runway; and paid pilot contracts that validate procurement. Do not assume grants are awarded. No valuation, investor commitment or existing cash balance was provided.",
            "Release capital against gates: discovery and co-design; secure/accessible pilot build; one or more paid delivery pilots; independent outcome review; and a scale decision. If no buyer commits after discovery, reduce scope and reprice rather than spend the full plan."
        ],
        "tables": [[
            ["Use of funds", "KES m", "Share"],
            ["Core product and engineering team", "14.00", "40%"],
            ["Product, hosting and AI capacity", "5.25", "15%"],
            ["Curriculum and expert review", "3.50", "10%"],
            ["Accessibility co-design and evaluation", "3.50", "10%"],
            ["Pilot delivery and partnerships", "3.50", "10%"],
            ["Privacy, legal and security work", "2.10", "6%"],
            ["Administration and equipment", "1.75", "5%"],
            ["Contingency", "1.40", "4%"],
            ["Total", "35.00", "100%"],
        ]],
        "charts": ["funding_allocation", "cash_runway"],
    },
    {
        "title": "Implementation and Growth Roadmap",
        "paragraphs": [
            "Months 0–3: disability-led discovery, buyer interviews, legal/data mapping, content audit, accessibility backlog and pilot partner selection. Months 4–6: fix top task blockers, establish support/safeguarding, test low-data and screen-reader journeys, contract the first paid pilot and measure baseline.",
            "Months 7–12: deliver a controlled cohort, complete curriculum subject review, measure outcomes, test employer quality and renewals, and close security and backup gaps. Months 13–18: repeat only what worked, publish a transparent impact note, build a renewal pipeline and decide whether to expand beyond the first counties.",
            "Months 19–36: expand across Kenya only when the pilot has repeatable delivery economics and accessibility evidence; then assess East African localization and regulation. Hardware companion and sign-language R&D require separate feasibility and partner approval. Dates are relative to funding close, not commitments."
        ],
        "bullets": [
            "Gate 1: co-design and user safety approved.",
            "Gate 2: accessibility and production-readiness checks pass.",
            "Gate 3: paid pilot produces pre-agreed task/outcome evidence.",
            "Gate 4: renewals and delivery margin justify scaling."
        ],
        "charts": ["gantt", "growth_roadmap"],
    },
    {
        "title": "Long-Term Sustainability and Expansion Strategy",
        "paragraphs": [
            "Sustainability comes from diversified, mission-aligned income: institution contracts, paid employer services, recurring training, and grants for public-good accessibility and evidence. Avoid relying indefinitely on one grant or on high AI API usage. Core learning and matching should remain useful when a model provider is unavailable.",
            "Potential expansion includes more Kenyan counties, neighboring East African markets, specialized curriculum and assistive-tech partnerships. Every expansion requires local employer supply, language testing, privacy/legal review, partner economics and accessible support. Do not extrapolate Kenya census counts to other countries.",
            "The AI ACCESS COMPANION can grow from software assistance toward speech/text and multilingual services. A physical talking doll is a separate hardware venture with manufacturing, safety, maintenance and distribution requirements; defer until user research demonstrates a need that a phone-based interface cannot meet."
        ],
        "bullets": [
            "Run a climate/responsible-compute review of model choice and usage.",
            "Build open, portable learning content and retain learner data portability.",
            "Set a revenue concentration ceiling and maintain a funded support model."
        ],
        "charts": ["sustainability", "regional_expansion"],
    },
    {
        "title": "Conclusion and Investment Opportunity",
        "paragraphs": [
            "INUA AI has a compelling inclusive-product thesis and a functioning MVP that connects learning, work and entrepreneurship. Its strongest investor case is as a partner-led, evidence-building pilot with a clear human-control model—not as a proven scaled marketplace or hardware platform.",
            "The proposed KES 35m plan funds 18 months of product hardening, disability-led validation, content completion, partner delivery, privacy/security work and a measurable pilot. The next investment decision should depend on credible partner demand, user task success, safety review and unit economics.",
            "The opportunity is to build an inclusive AI-powered ecosystem that enables persons with disabilities and underserved communities to learn, work, build businesses and participate meaningfully in the digital economy. The responsible path is to prove that promise with users, partners and audited evidence before claiming it as impact."
        ],
        "bullets": [
            "Invite: disability-led organizations, TVET/community partners, inclusive employers, county programmes, foundations and patient impact investors.",
            "Requested next step: a structured discovery and pilot-design conversation; no partnership is implied by inclusion in this plan."
        ],
        "charts": ["investment_thesis"],
    },
]


CHARTS = {
    "overview": ("INUA AI at a glance", "cards", ["LEARN\nAccessible digital skills", "WORK\nSkills → preparation → confirmed application", "GROW\nBusiness planning and next steps"], "Current MVP scope; commercial outcomes are not yet validated."),
    "three_pillars": ("Three-pillar ecosystem", "flow", ["LEARN\nSkills + modules", "WORK\nJobs + career prep", "GROW\nBusiness plan"], "Three current product pillars connected by one preference-aware profile."),
    "value_proposition": ("Value proposition", "cards", ["Learners\nFree access; clear next step", "Institutions\nCohort delivery; consented outcomes", "Employers\nSkills-first hiring; inclusion support"], "Value hypotheses to validate in paid pilots; no customer commitments supplied."),
    "pillars_value": ("Values translated into product", "cards", ["Agency\nReview before action", "Truth\nMissing facts stay missing", "Inclusion\nPreferences, not diagnosis", "Accountability\nMeasure outcomes and harm"], "Product commitments grounded in current code/docs and proposed governance."),
    "internet_access": ("Kenya internet use, all population", "line", ["2019", "2024"], "World Bank IT.NET.USER.ZS: 22.67% (2019), 34.98% (2024). Not disability-disaggregated."),
    "journey": ("Learner journey and decision points", "flow", ["Choose goal", "Learn / identify gap", "Prepare CV", "Practice interview", "Review + confirm"], "Product journey; consent and human choice remain explicit."),
    "customer_journey": ("One profile, three pathways", "flow", ["Goal", "Learn", "Work", "Grow", "Review next step"], "Workflow concept; actual outcomes depend on user and partner context."),
    "employment_enterprise": ("Employment and enterprise workflows", "flow", ["Job goal → match → gap → lesson → CV → interview → confirmed application", "Business idea → audience → channel → cost/price → marketing → 30-day test"], "Current flows in the MVP; business outputs are planning aids, not professional advice."),
    "feature_maturity": ("ACCESS COMPANION: maturity, not promise", "matrix", ["Capability|Status|Evidence", "Web companion|Implemented|Chat + tool calling", "Read aloud|Implemented|Browser speech synthesis", "Speech input|Implemented, browser-dependent|SpeechRecognition API", "Sign-to-text|Proposed|Not implemented", "Talking doll|Proposed|No hardware prototype"], "Maturity status reflects reviewed repository; provider/browser dependencies apply."),
    "companion_architecture": ("ACCESS COMPANION architecture", "flow", ["User preference + input", "Web companion / browser speech", "Rules + constrained AI tools", "Verified app data", "User reviews next step"], "Current software design; no physical device or sign-language engine."),
    "platform_architecture": ("Platform architecture", "flow", ["React/Vite interface", "Flask API + role checks", "Services + constrained AI tools", "SQLAlchemy → SQLite dev / PostgreSQL config", "User-controlled outcome"], "Architecture from repository; production PostgreSQL has not been staging-tested."),
    "ai_learning": ("AI-supported learning path", "flow", ["User goal", "Profile/progress retrieval", "Course/lesson recommendation", "Notes + exercises + exam", "Human-reviewed progress"], "AI may suggest; content and completion rules remain app-controlled."),
    "market_landscape": ("Market landscape: complementary layers", "cards", ["Public digital-work programmes", "Job and career platforms", "TVET / NGO learning", "Assistive technology + human support"], "Category map, not market share or a comprehensive competitor census."),
    "market_opportunity": ("Digital reach is growing, but access is not universal", "line", ["2019", "2024"], "World Bank all-population internet-use estimate; it cannot be applied directly to disabled learners."),
    "tam_sam_som": ("Kenya beneficiary sizing: people, not revenue", "bar", ["Census baseline", "Illustrative SAM", "Year-5 supported learner target"], "918,270 KNBS 2019 count; SAM = 25% assumed; SOM = 2,500 target. No monetary market size asserted."),
    "sam_sensitivity": ("SAM sensitivity to reach assumption", "bar", ["15% planning filter", "25% planning filter", "35% planning filter"], "Applied to 918,270 2019 census baseline; filters are assumptions, not measured reach."),
    "customer_segments": ("Who uses, who pays", "cards", ["Learners\nBeneficiary + user", "Institutions\nPrimary payer", "Employers\nService buyer", "Sponsors\nAccess funder"], "Illustrative stakeholder map; not customer counts."),
    "personas": ("Research personas to validate", "cards", ["Short-step / read-aloud learner", "Keyboard-first jobseeker", "Intermittent-data learner", "Micro-entrepreneur"], "Need-based hypotheses, not demographic evidence or user-research findings."),
    "competitor_matrix": ("Competitive alternatives (directional)", "matrix", ["Alternative|Primary value|INUA relationship", "Ajira Digital|Digital work programme|Potential channel / substitute", "BrighterMonday|Job discovery|Job-market alternative", "Fuzu|Career and jobs|Career alternative", "TVET / NGO|Training and support|Delivery partner / substitute"], "Based on public positioning; no feature or market-share audit is claimed."),
    "differentiation": ("INUA's differentiation hypothesis", "cards", ["Connected pathway\nLearning to work/grow", "Preference-led UX\nNo diagnosis-first onboarding", "Truth safeguards\nNo fabricated CV; no auto-apply", "Partner-led access\nFree learner entry"], "Hypotheses, to be tested against user outcomes and competitor walkthroughs."),
    "positioning": ("Positioning map (qualitative)", "matrix", ["Axis|Low|High", "X|Single-purpose listings|Connected Learn–Work–Grow", "Y|General access|Preference-led design"], "Directional product-scope assessment; not a researched quality score."),
    "value_chain": ("Value chain and proof", "flow", ["Accessible discovery", "Skill and career support", "Human decision", "Employer / business outcome", "Measure + improve"], "Outcome path; no guaranteed placement or revenue."),
    "business_model": ("Free learner access, funded delivery", "flow", ["Institution / employer / sponsor pays", "INUA delivers accessible platform + service", "Learner uses Learn / Work / Grow free", "Consent-based aggregate outcomes"], "Proposed commercial model; payer willingness to pay is unvalidated."),
    "revenue_streams": ("Year-5 expected revenue mix", "bar", ["Institution contracts", "Employer services", "Cohort implementations"], "Illustrative counts × assumed fees; KES millions. No signed contracts."),
    "marketing_funnel": ("Evidence-led acquisition funnel", "flow", ["Trusted referral", "Accessible consent", "Activation", "Core task completed", "Return / progression", "Outcome + renewal"], "Stages are measurement points; conversion rates are not yet known."),
    "acquisition_channels": ("Proposed acquisition channels", "cards", ["OPDs / disability-led groups", "TVETs + community hubs", "Public programmes", "Inclusive employers"], "Prospective channels only; no signed partnerships."),
    "partnership_ecosystem": ("Partnership ecosystem", "flow", ["Disabled-led design partner", "Training / TVET delivery", "Employer vacancy supply", "Institutional payer", "Independent evaluator"], "Target roles, not existing relationships."),
    "partner_pipeline": ("Partner development sequence", "flow", ["Listen", "Co-design", "Scope + data terms", "Paid pilot", "Measure", "Renew or stop"], "Stage gates; no partner commitments supplied."),
    "operating_model": ("Minimum operating capabilities", "cards", ["Product + engineering", "Accessibility + research", "Content + learning", "Partnerships + support", "Privacy + security"], "Role design; named team and qualifications were not provided."),
    "governance": ("Responsible AI governance loop", "flow", ["Define purpose + data", "Test with users", "Monitor quality + harm", "Escalate / pause", "Document change"], "Proposed governance process; implement before scaling."),
    "roadmap": ("Technology roadmap (relative to funding close)", "roadmap", ["0–3m", "4–6m", "7–12m", "13–18m"], "Planning sequence, not committed delivery dates."),
    "accessibility_workflow": ("Accessibility validation workflow", "flow", ["Co-design", "Keyboard + screen reader", "Contrast + zoom + reflow", "Low-data mobile", "Disabled-user task test", "Fix + retest"], "WCAG 2.2 is a reference; no conformance claim."),
    "privacy_lifecycle": ("Privacy lifecycle", "flow", ["Minimize", "Explain + consent", "Secure processing", "Restrict + retain", "Access / delete", "Review incidents"], "Governance design aligned to Kenya Data Protection Act; counsel review required."),
    "theory_of_change": ("Theory of change", "flow", ["Inputs\nAccessible product + partners", "Activities\nLearn / prepare / plan", "Outputs\nTasks completed", "Outcomes\nOpportunity progression", "Impact\nGreater participation"], "Causal pathway is a hypothesis to evaluate; impact not yet measured."),
    "impact_dashboard": ("Impact dashboard: define before pilot", "matrix", ["Metric|Definition|Target", "Task success|Unaided completion|Set baseline", "Learning|Topics/exams passed|Set after pilot", "Employment|Interview / job outcome|Track with consent", "Agency|User-reported control|Set instrument", "Safety|Complaints / incidents|Zero tolerance"], "Targets intentionally left for pre-pilot agreement; no outcome claims."),
    "swot": ("SWOT (internal assessment)", "matrix", ["Strengths|Weaknesses", "Integrated journey; human confirmation|Incomplete content; no disabled-user validation", "Tool-using AI; preference controls|No proven buyer demand; provider dependence", "Opportunities|Threats", "Partner-funded cohorts; employer services|Connectivity, privacy, AI harm, incumbent response", "Localized accessibility|Procurement and sustainability risk"], "Qualitative management assessment; revisit after discovery."),
    "risk_heatmap": ("Risk heatmap (management ratings)", "matrix", ["Risk|Likelihood / impact (1–5)|Priority", "Accessibility exclusion|4 / 5|Critical", "Privacy breach|3 / 5|High", "AI hallucination / bias|3 / 5|High", "Weak buyer demand|4 / 4|High", "Job quality / fraud|3 / 5|High", "Cloud / AI cost shock|3 / 3|Moderate"], "Ordinal management judgments; not measured probabilities."),
    "risk_register": ("Risk ownership and control", "cards", ["Accessibility\nCo-design + test", "Privacy\nMinimize + assess", "AI quality\nGround + human review", "Demand\nPaid discovery gates", "Supply\nEmployer verification"], "Controls to implement and evidence; residual risks remain."),
    "revenue_projection": ("Expected-case revenue projection", "line", ["Y1", "Y2", "Y3", "Y4", "Y5"], "Assumption-based KES m: 3.80, 7.60, 14.95, 24.25, 38.00; not actual revenue."),
    "scenario_financials": ("Five-year revenue scenarios", "line", ["Y1", "Y2", "Y3", "Y4", "Y5"], "Illustrative earned revenue in KES m; contract counts × unvalidated fees."),
    "opex_breakdown": ("Year-1 operating-cost assumptions", "bar", ["People", "Content", "Cloud + AI", "Accessibility", "Sales + partners", "Legal + security", "Admin"], "KES m before 10% contingency; internal planning assumptions, not vendor quotes."),
    "funding_allocation": ("Proposed KES 35m use of funds", "bar", ["Team", "Product + cloud", "Curriculum", "Accessibility", "Pilots + partners", "Legal + security", "Admin + equipment", "Contingency"], "18-month funding allocation; not a confirmed budget."),
    "cash_runway": ("18-month runway bridge", "bar", ["18-month operating cost", "Initial capex", "Expected receipts", "Reserve", "Target raise"], "Based on expected case; KES m, amounts are assumptions. Raise rounded to KES 35m."),
    "cashflow_projection": ("Illustrative cash balance, expected case", "line", ["Y1", "Y2", "Y3", "Y4", "Y5"], "Starts with KES 35m; assumes no follow-on financing. Negative cash flags an additional-funding need, not a planned overdraft."),
    "p_and_l": ("Expected-case revenue and operating cost", "line", ["Y1", "Y2", "Y3", "Y4", "Y5"], "KES m; operating result before tax, financing and grants."),
    "break_even": ("Operating break-even comparison", "line", ["Y1", "Y2", "Y3", "Y4", "Y5"], "Revenue vs operating cost, KES m; expected case approaches break-even in Y5."),
    "scenario_comparison": ("Scenario comparison: Year-5 result", "bar", ["Conservative", "Expected", "Accelerated"], "Operating result in Year 5, KES m; derived from unvalidated counts and costs."),
    "gantt": ("18-month implementation plan", "roadmap", ["0–3m", "4–6m", "7–12m", "13–18m"], "Relative milestones; dates begin at funding close and depend on gates."),
    "growth_roadmap": ("Growth gates", "flow", ["Co-design", "Kenya pilot", "Renewal + unit economics", "County expansion", "East Africa assessment"], "Expansion is conditional, not a commitment."),
    "sustainability": ("Sustainable operating loop", "flow", ["Institution revenue", "Free learner access", "Measured outcomes", "Renewal + improvement"], "Proposed model; requires paid renewals and cost control."),
    "regional_expansion": ("Market expansion sequence", "flow", ["Kenya evidence", "County replication", "Country legal + language study", "Partner-led regional pilot"], "No regional users, sales or partnerships are claimed."),
    "investment_thesis": ("Investment thesis", "cards", ["Build\nAccessible connected pathway", "Prove\nPaid pilot + user outcomes", "Scale\nRenewals + safeguards"], "Milestone investment case, not a traction claim."),
}


BASE_COUNTS = {
    "Conservative": {"institutions": [1, 2, 4, 6, 8], "employers": [2, 3, 5, 7, 10], "cohorts": [1, 2, 3, 4, 5], "costs": [24.09, 25.29, 26.55, 27.87, 29.27]},
    "Expected": {"institutions": [3, 6, 12, 20, 30], "employers": [4, 8, 15, 25, 40], "cohorts": [2, 4, 8, 12, 20], "cost_growth": 1.12},
    "Accelerated": {"institutions": [5, 10, 20, 35, 55], "employers": [8, 16, 32, 52, 80], "cohorts": [4, 8, 14, 24, 40], "costs": [25, 29, 34, 40, 46]},
}
PRICE = {"institutions": 0.6, "employers": 0.25, "cohorts": 0.5}  # KES millions
BASE_COSTS = [24.09, 26.98, 30.22, 33.84, 37.91]


def chart_path(name: str) -> Path:
    return CHART_DIR / f"{name}.png"


def style_axis(ax):
    ax.set_facecolor(BG)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.tick_params(colors=GREY, labelsize=8)
    ax.grid(axis="x", color=BORDER, linewidth=0.7, alpha=0.7)
    ax.set_axisbelow(True)


def chart_values(name: str):
    if name in ("internet_access", "market_opportunity"):
        return [22.67, 34.98], ["2019", "2024"], "Internet users (% of total population)"
    if name == "tam_sam_som":
        return [918270, 229568, 2500], ["TAM\ncensus baseline", "SAM\n25% assumption", "SOM\nyear-5 target"], "People (not revenue)"
    if name == "sam_sensitivity":
        return [137741, 229568, 321395], ["15% filter", "25% filter", "35% filter"], "People, calculated from KNBS 2019 baseline"
    if name == "revenue_streams":
        return [18, 10, 10], ["Institution contracts", "Employer services", "Cohort delivery"], "KES millions, Year 5 expected case"
    if name == "revenue_projection":
        return [3.8, 7.6, 14.95, 24.25, 38.0], ["Y1", "Y2", "Y3", "Y4", "Y5"], "Revenue (KES m)"
    if name == "opex_breakdown":
        return [12, 1.8, 2.4, 1.5, 1.8, 1.2, 1.2], ["People", "Content", "Cloud + AI", "Access", "Sales", "Legal", "Admin"], "KES m, pre-contingency"
    if name == "funding_allocation":
        return [14, 5.25, 3.5, 3.5, 3.5, 2.1, 1.75, 1.4], ["Team", "Product", "Curriculum", "Access", "Pilots", "Legal", "Admin", "Reserve"], "KES millions"
    if name == "cash_runway":
        return [37.58, 1.4, -7.6, 3.62, 35], ["18m opex", "Capex", "Receipts", "Reserve", "Raise"], "KES millions; receipts offset use"
    if name == "scenario_comparison":
        vals = []
        for scenario in ("Conservative", "Expected", "Accelerated"):
            rev = sum(BASE_COUNTS[scenario][k][-1] * PRICE[k] for k in PRICE)
            costs = BASE_COUNTS[scenario].get("costs", BASE_COSTS)[-1]
            vals.append(round(rev - costs, 2))
        return vals, ["Conservative", "Expected", "Accelerated"], "Year-5 operating result (KES m)"
    return None


def render_chart(name: str):
    title, kind, data, note = CHARTS[name]
    fig, ax = plt.subplots(figsize=(8.8, 3.8), dpi=180)
    fig.patch.set_facecolor(BG)
    fig.subplots_adjust(left=0.11, right=0.97, top=0.80, bottom=0.22)
    fig.suptitle(title, x=0.11, y=0.96, ha="left", fontsize=14, fontweight="bold", color=GREEN)

    vals = chart_values(name)
    if name == "scenario_financials":
        years = ["Y1", "Y2", "Y3", "Y4", "Y5"]
        for label, color in [( "Conservative", GREY), ("Expected", GREEN), ("Accelerated", TEAL)]:
            s = BASE_COUNTS[label]
            rev = [sum(s[k][i] * PRICE[k] for k in PRICE) for i in range(5)]
            ax.plot(years, rev, marker="o", linewidth=2.3, label=label, color=color)
        ax.set_ylabel("Revenue (KES m)", color=GREY)
        ax.legend(frameon=False, loc="upper left", ncol=3, fontsize=8)
        ax.grid(axis="y", color=BORDER)
    elif name in ("p_and_l", "break_even"):
        years = ["Y1", "Y2", "Y3", "Y4", "Y5"]
        rev = [3.8, 7.6, 14.95, 24.25, 38.0]
        ax.plot(years, rev, marker="o", linewidth=2.5, label="Revenue", color=GREEN)
        ax.plot(years, BASE_COSTS, marker="o", linewidth=2.5, label="Operating cost", color=GOLD)
        ax.fill_between(range(5), rev, BASE_COSTS, color=TEAL, alpha=0.12)
        ax.set_ylabel("KES millions", color=GREY)
        ax.legend(frameon=False, loc="upper left", ncol=2, fontsize=8)
        ax.grid(axis="y", color=BORDER)
    elif name == "risk_heatmap":
        ax.clear()
        ax.set_facecolor(WHITE)
        ax.set_xlim(0.5, 5.5)
        ax.set_ylim(0.5, 5.5)
        colors_grid = ["#E8F3EF", "#D7E9E1", "#F8EBCB", "#F6D6B8", "#E9B5A7"]
        for x in range(1, 6):
            for y in range(1, 6):
                color = colors_grid[min(4, max(0, x + y - 2))]
                ax.add_patch(Rectangle((x - 0.48, y - 0.48), 0.96, 0.96, facecolor=color, edgecolor=WHITE, linewidth=1.5))
        points = [("Access", 4, 5), ("Privacy", 3, 5), ("AI harm", 3, 5), ("Demand", 4, 4), ("Vacancy", 3, 5), ("Cost", 3, 3)]
        for label, x, y in points:
            ax.scatter(x, y, s=90, color=GREEN, edgecolor=WHITE, linewidth=1.1, zorder=3)
            ax.annotate(label, (x, y), xytext=(5, 6), textcoords="offset points", fontsize=7, color=DARK)
        ax.set_xticks(range(1, 6), ["1", "2", "3", "4", "5"])
        ax.set_yticks(range(1, 6), ["1", "2", "3", "4", "5"])
        ax.set_xlabel("Likelihood (1 = low, 5 = high)", color=GREY, fontsize=8)
        ax.set_ylabel("Impact (1 = low, 5 = high)", color=GREY, fontsize=8)
        ax.grid(False)
    elif name == "gantt":
        tasks = [
            ("Discovery + co-design", 0, 3),
            ("Accessibility + privacy review", 0, 6),
            ("MVP hardening", 2, 6),
            ("Pilot contracting", 3, 6),
            ("Controlled cohort", 6, 12),
            ("Evaluation + iteration", 10, 15),
            ("Renewal + scale gate", 15, 18),
        ]
        ax.clear()
        ax.set_facecolor(WHITE)
        for i, (label, start, end) in enumerate(tasks):
            ax.barh(i, end - start, left=start, color=GREEN if i % 2 == 0 else TEAL, height=0.55)
            ax.text(start + (end - start) / 2, i, f"{start}–{end}m", color=WHITE, ha="center", va="center", fontsize=7, fontweight="bold")
        ax.set_yticks(range(len(tasks)), [t[0] for t in tasks], fontsize=7)
        ax.invert_yaxis()
        ax.set_xlim(0, 18)
        ax.set_xticks([0, 3, 6, 9, 12, 15, 18], ["0", "3", "6", "9", "12", "15", "18"])
        ax.set_xlabel("Months from funding close", color=GREY, fontsize=8)
        ax.grid(axis="x", color=BORDER)
    elif name == "cashflow_projection":
        years = ["Y1", "Y2", "Y3", "Y4", "Y5"]
        cash = []
        opening = 35.0
        capex = [1.4, 0, 0, 0, 0]
        rev = [3.8, 7.6, 14.95, 24.25, 38.0]
        for i in range(5):
            opening = opening + rev[i] - BASE_COSTS[i] - capex[i]
            cash.append(opening)
        ax.plot(years, cash, marker="o", linewidth=2.5, color=GREEN)
        ax.axhline(0, color=GOLD, linewidth=1.5)
        ax.set_ylabel("Closing cash (KES m)", color=GREY)
        ax.grid(axis="y", color=BORDER)
    elif kind == "line" and vals:
        values, labels, ylabel = vals
        ax.plot(labels, values, marker="o", linewidth=2.5, color=GREEN)
        ax.set_ylabel(ylabel, color=GREY)
        ax.grid(axis="y", color=BORDER)
        for i, value in enumerate(values):
            ax.annotate(f"{value:g}", (i, value), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8, color=DARK)
    elif vals:
        values, labels, ylabel = vals
        colors_list = [GREEN, TEAL, GOLD, "#76B7A0", "#9CB7AA", "#A9B6B0", "#C2C9C5", "#D7DCD9"]
        ax.bar(range(len(values)), values, color=colors_list[:len(values)], width=0.62, edgecolor="none")
        ax.set_xticks(range(len(labels)), labels, fontsize=8)
        ax.set_ylabel(ylabel, color=GREY)
        if name == "tam_sam_som":
            ax.set_yscale("log")
        for i, v in enumerate(values):
            label = f"{v:,.0f}" if abs(v) >= 1000 else f"{v:g}"
            ax.text(i, v * (1.04 if v >= 0 else 0.9), label, ha="center", va="bottom", fontsize=8, color=DARK)
    elif kind == "matrix":
        rows = data
        n = len(rows)
        ax.axis("off")
        for idx, row in enumerate(rows):
            y = 0.87 - idx * min(0.78 / max(n, 1), 0.18)
            cells = row.split("|")
            for col, cell in enumerate(cells):
                x = 0.03 + col * (0.94 / max(len(cells), 1))
                w = 0.94 / max(len(cells), 1) - 0.012
                ax.add_patch(FancyBboxPatch((x, y - 0.11), w, 0.095, boxstyle="round,pad=0.007", facecolor=GREEN if idx == 0 else (BG if idx % 2 else WHITE), edgecolor=BORDER, transform=ax.transAxes))
                ax.text(x + 0.015, y - 0.063, cell, transform=ax.transAxes, ha="left", va="center", fontsize=7.1, color=WHITE if idx == 0 else DARK, wrap=True)
    elif kind == "roadmap":
        ax.axis("off")
        for i, item in enumerate(data):
            x = 0.03 + i * (0.93 / len(data))
            w = 0.93 / len(data) - 0.025
            ax.add_patch(FancyBboxPatch((x, 0.46), w, 0.30, boxstyle="round,pad=0.018", facecolor=GREEN if i % 2 == 0 else TEAL, edgecolor="none", transform=ax.transAxes))
            ax.text(x + w / 2, 0.61, item, transform=ax.transAxes, ha="center", va="center", color=WHITE, fontsize=10, fontweight="bold")
            if i < len(data) - 1:
                ax.add_patch(FancyArrowPatch((x + w, 0.61), (x + w + 0.015, 0.61), arrowstyle="-|>", mutation_scale=12, color=GOLD, transform=ax.transAxes))
    else:
        ax.axis("off")
        items = data
        n = len(items)
        gap = 0.02
        w = (0.94 - (n - 1) * gap) / n
        for i, item in enumerate(items):
            x = 0.03 + i * (w + gap)
            ax.add_patch(FancyBboxPatch((x, 0.36), w, 0.40, boxstyle="round,pad=0.02", facecolor=GREEN if i % 2 == 0 else TEAL, edgecolor="none", transform=ax.transAxes))
            ax.text(x + w / 2, 0.56, item, transform=ax.transAxes, ha="center", va="center", color=WHITE, fontsize=8, wrap=True)
            if i < n - 1:
                ax.add_patch(FancyArrowPatch((x + w, 0.56), (x + w + gap * 0.8, 0.56), arrowstyle="-|>", mutation_scale=12, color=GOLD, transform=ax.transAxes))
    fig.text(0.11, 0.04, textwrap.fill(note, 150), fontsize=7.3, color=GREY, ha="left")
    fig.savefig(chart_path(name), facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def make_all_charts():
    for name in CHARTS:
        render_chart(name)


def fmt_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def build_markdown():
    out = [
        "# INUA AI — Business Plan",
        f"**Investor and partner discussion draft · Kenya · {AS_OF}**",
        "",
        "> Planning document, not an offer of securities. Market sizing, fees, volumes, costs and forecasts are assumptions unless specifically cited. No revenue, users, contracts, partnerships or outcomes are claimed.",
        "",
        "## Executive summary",
        "",
    ]
    for p in SECTIONS[0]["paragraphs"]:
        out += [p, ""]
    out += ["## Contents", ""] + [f"{i}. {s['title']}" for i, s in enumerate(SECTIONS, 1)]
    for i, section in enumerate(SECTIONS, 1):
        out += ["", f"## {i}. {section['title']}", ""]
        out += [p for p in section["paragraphs"]]
        if section.get("bullets"):
            out += ["", *[f"- {b}" for b in section["bullets"]]]
        for table in section.get("tables", []):
            out += ["", "| " + " | ".join(table[0]) + " |", "| " + " | ".join(["---"] * len(table[0])) + " |"]
            out += ["| " + " | ".join(row) + " |" for row in table[1:]]
        for chart in section.get("charts", []):
            out += ["", f"![{CHARTS[chart][0]}](visualizations/{chart}.png)", f"*{CHARTS[chart][3]}*"]
    out += ["", "## Sources", ""]
    for i, (title, url, note) in enumerate(SOURCES, 1):
        out += [f"[{i}] {title}. {url}. {note}", ""]
    out += ["## Model notes", "", "All scenario counts, prices, cost levels, growth rates, reach filters and targets in the financial model are management assumptions for planning. They are not actual results, customer commitments, market research findings or guarantees."]
    (ROOT / "Business-Plan-Source.md").write_text("\n".join(out), encoding="utf-8")


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("INUA AI  |  ")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor.from_string(GREY.lstrip("#"))
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill.lstrip("#"))
    tc_pr.append(shd)


def add_docx_table(doc, data):
    table = doc.add_table(rows=0, cols=len(data[0]))
    table.style = "Light Shading Accent 1"
    for r, row in enumerate(data):
        cells = table.add_row().cells
        for j, value in enumerate(row):
            cells[j].text = value
            cells[j].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cells[j].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(8)
                    run.font.color.rgb = RGBColor.from_string(WHITE.lstrip("#") if r == 0 else DARK.lstrip("#"))
                    if r == 0:
                        run.bold = True
            if r == 0:
                set_cell_shading(cells[j], GREEN)
            elif r % 2 == 0:
                set_cell_shading(cells[j], BG)
    doc.add_paragraph()


def add_docx_toc(doc):
    p = doc.add_paragraph()
    r = p.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-2" \\h \\z \\u '
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "Open in Word and update the table to populate page numbers."
    fld_char3 = OxmlElement("w:fldChar")
    fld_char3.set(qn("w:fldCharType"), "end")
    r._r.append(fld_char1)
    r._r.append(instr)
    r._r.append(fld_char2)
    r._r.append(text)
    r._r.append(fld_char3)


def build_docx(path: Path, summary=False):
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.72)
    section.bottom_margin = Inches(0.70)
    section.left_margin = Inches(0.78)
    section.right_margin = Inches(0.78)
    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(9.5)
    normal.font.color.rgb = RGBColor.from_string(DARK.lstrip("#"))
    normal.paragraph_format.space_after = Pt(6)
    for name, size in (("Title", 30), ("Heading 1", 19), ("Heading 2", 12)):
        st = doc.styles[name]
        st.font.name = "Aptos Display"
        st.font.size = Pt(size)
        st.font.color.rgb = RGBColor.from_string(GREEN.lstrip("#"))
        st.font.bold = True
    footer = section.footer.paragraphs[0]
    add_page_number(footer)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(90)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("INUA AI")
    r.bold = True
    r.font.size = Pt(34)
    r.font.color.rgb = RGBColor.from_string(GREEN.lstrip("#"))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Learn. Work. Grow. On your terms.")
    r.font.size = Pt(18)
    r.font.color.rgb = RGBColor.from_string(DARK.lstrip("#"))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(24)
    p.add_run("Inclusive AI technology for digital skills, employment and entrepreneurship").italic = True
    doc.add_picture(str(chart_path("three_pillars")), width=Inches(6.3))
    p = doc.add_paragraph(f"Investor and partner discussion draft  |  Kenya  |  {AS_OF}")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].font.color.rgb = RGBColor.from_string(GREY.lstrip("#"))
    p = doc.add_paragraph("MVP stage · planning assumptions clearly labeled · no unverified traction claimed")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].font.size = Pt(9)
    p.runs[0].font.color.rgb = RGBColor.from_string(GREY.lstrip("#"))

    doc.add_page_break()
    doc.add_heading("Important basis and limitations", level=1)
    doc.add_paragraph("This plan is a decision-support document, not an offer of securities, legal advice, an audited forecast or a claim of commercial traction. No founder biographies, signed partnerships, paid customers, user outcomes, valuation or existing funding were supplied. Financial prices, contract counts, staffing costs, adoption filters and targets are explicitly illustrative management assumptions. Verify all market, legal and technology claims before external publication.")
    doc.add_paragraph("Product maturity is stated conservatively. The existing web assistant and browser-dependent speech features are distinct from proposed hardware, sign-language interpretation and sign-to-text. The current platform certificate is not an accredited qualification. Accessibility conformance and inclusive user outcomes have not been independently demonstrated.")
    doc.add_page_break()
    doc.add_heading("Executive Summary", level=1)
    for ptxt in SECTIONS[0]["paragraphs"]:
        doc.add_paragraph(ptxt)
    for item in SECTIONS[0]["bullets"]:
        doc.add_paragraph(item, style="List Bullet")
    for chart in SECTIONS[0]["charts"]:
        doc.add_picture(str(chart_path(chart)), width=Inches(6.25))
        p = doc.add_paragraph(CHARTS[chart][3])
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.runs[0].italic = True
        p.runs[0].font.size = Pt(8)
        p.runs[0].font.color.rgb = RGBColor.from_string(GREY.lstrip("#"))
    doc.add_page_break()
    doc.add_heading("Contents", level=1)
    add_docx_toc(doc)
    doc.add_page_break()

    selected = SECTIONS[1:] if not summary else SECTIONS[:1]
    for number, item in enumerate(selected, 1):
        if not summary:
            doc.add_page_break()
            doc.add_heading(f"{number + 1:02d}  {item['title']}", level=1)
            for ptxt in item["paragraphs"]:
                doc.add_paragraph(ptxt)
            for bullet in item.get("bullets", []):
                doc.add_paragraph(bullet, style="List Bullet")
            for table in item.get("tables", []):
                add_docx_table(doc, table)
            for chart in item.get("charts", []):
                doc.add_picture(str(chart_path(chart)), width=Inches(6.25))
                p = doc.add_paragraph(CHARTS[chart][3])
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if p.runs:
                    p.runs[0].italic = True
                    p.runs[0].font.size = Pt(8)
                    p.runs[0].font.color.rgb = RGBColor.from_string(GREY.lstrip("#"))

    if not summary:
        doc.add_page_break()
        doc.add_heading("Research and source notes", level=1)
        doc.add_paragraph("Sources were accessed or recorded for this draft on " + AS_OF + ". Where a source is global or all-population, it is not used as a disability-specific Kenyan estimate.")
        for i, (title, url, note) in enumerate(SOURCES, 1):
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(5)
            run = p.add_run(f"[{i}] {title}. ")
            run.bold = True
            p.add_run(url + ". " + note)
        doc.add_page_break()
        doc.add_heading("Model assumptions and use", level=1)
        doc.add_paragraph("The accompanying workbook is editable and formula-driven. Prices and volumes are starting hypotheses to be replaced after buyer discovery. Grants and financing are excluded from earned revenue. Expected-case revenue assumes 3/6/12/20/30 institutional contract-years, 4/8/15/25/40 employer service-years and 2/4/8/12/20 cohort implementations over Years 1–5. Scenario costs are planning envelopes; they are not vendor quotes.")
        doc.add_paragraph("The proposed KES 35m financing target is intended to fund an 18-month pilot runway and reserve. Reforecast monthly cash before fundraising. A negative five-year cash balance without follow-on financing is a warning flag, not a planned operating condition.")
        doc.add_heading("Current product proof and open diligence", level=2)
        doc.add_paragraph("Observed in a local demo: learner job matching and explanation, accessible profile preferences, learning topics/exercises and certificate verification, CV missing-information prompts, interview feedback, business planning, employer job/candidate views, and admin moderation pages. At the time of review, frontend tests passed and production build succeeded; the backend suite had one test error from an undefined `png` helper in the working test file. No production PostgreSQL/Docker deployment, user study, formal accessibility audit, independent security audit or paying pilot was verified.")
        doc.save(path)


class PlanDoc(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(filename, pagesize=A4, leftMargin=19 * mm, rightMargin=19 * mm, topMargin=19 * mm, bottomMargin=18 * mm, title="INUA AI Business Plan", author="INUA AI")
        self._toc_entry_count = 0
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="normal")
        self.addPageTemplates([PageTemplate(id="plan", frames=[frame], onPage=self.header_footer)])

    def beforeDocument(self):
        self._toc_entry_count = 0

    def header_footer(self, canvas, doc):
        if doc.page > 1:
            canvas.saveState()
            canvas.setStrokeColor(colors.HexColor(BORDER))
            canvas.setLineWidth(0.5)
            canvas.line(self.leftMargin, A4[1] - 13 * mm, A4[0] - self.rightMargin, A4[1] - 13 * mm)
            canvas.setFont(PDF_FONT, 7.5)
            canvas.setFillColor(colors.HexColor(GREY))
            canvas.drawString(self.leftMargin, 9 * mm, "INUA AI  |  Investor and partner discussion draft")
            canvas.drawRightString(A4[0] - self.rightMargin, 9 * mm, f"{doc.page}")
            canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == "SectionTitle":
            text = flowable.getPlainText()
            self._toc_entry_count += 1
            key = "sec-%d" % self._toc_entry_count
            self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (0, text, self.page, key))


def pdf_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", fontName=PDF_FONT_BOLD, fontSize=30, leading=36, textColor=colors.HexColor(GREEN), alignment=TA_CENTER, spaceAfter=12))
    styles.add(ParagraphStyle(name="CoverSub", fontName=PDF_FONT, fontSize=15, leading=20, textColor=colors.HexColor(DARK), alignment=TA_CENTER, spaceAfter=14))
    styles.add(ParagraphStyle(name="SectionTitle", fontName=PDF_FONT_BOLD, fontSize=17, leading=21, textColor=colors.HexColor(GREEN), spaceAfter=9, keepWithNext=True))
    styles.add(ParagraphStyle(name="BodyPlan", fontName=PDF_FONT, fontSize=8.6, leading=12.4, textColor=colors.HexColor(DARK), spaceAfter=6))
    styles.add(ParagraphStyle(name="BulletPlan", parent=styles["BodyPlan"], leftIndent=12, firstLineIndent=-7, bulletIndent=1, spaceAfter=3))
    styles.add(ParagraphStyle(name="CaptionPlan", fontName=PDF_FONT_ITALIC, fontSize=7.4, leading=9.5, textColor=colors.HexColor(GREY), alignment=TA_CENTER, spaceAfter=7))
    styles.add(ParagraphStyle(name="SmallPlan", fontName=PDF_FONT, fontSize=7.4, leading=9.3, textColor=colors.HexColor(DARK), spaceAfter=4))
    return styles


def clean_paragraph(t: str) -> str:
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\[(\d+)\]", r"<super>[\1]</super>", t)
    return t


def pdf_table(data, styles):
    t = PdfTable(data, repeatRows=1, hAlign="LEFT", colWidths=None)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(GREEN)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), PDF_FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), PDF_FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 7.2),
        ("LEADING", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor(BORDER)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(BG)]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def build_pdf(path: Path):
    styles = pdf_styles()
    story = []
    story += [Spacer(1, 25 * mm), Paragraph("INUA AI", styles["CoverTitle"]), Paragraph("Learn. Work. Grow. On your terms.", styles["CoverSub"]), Spacer(1, 4 * mm)]
    story += [Paragraph("Inclusive AI technology for digital skills, employment and entrepreneurship", styles["BodyPlan"]), Spacer(1, 8 * mm)]
    story += [Image(str(chart_path("three_pillars")), width=170 * mm, height=74 * mm), Spacer(1, 8 * mm)]
    story += [Paragraph(f"Investor and partner discussion draft · Kenya · {AS_OF}", styles["CaptionPlan"]), Paragraph("MVP stage · planning assumptions clearly labeled · no unverified traction claimed", styles["CaptionPlan"]), PageBreak()]
    story += [Paragraph("Important basis and limitations", styles["SectionTitle"])]
    story += [Paragraph("This plan is a decision-support document, not an offer of securities, legal advice, an audited forecast or a claim of commercial traction. No founder biographies, signed partnerships, paid customers, user outcomes, valuation or existing funding were supplied. Financial prices, contract counts, staffing costs, adoption filters and targets are explicitly illustrative management assumptions. Verify all market, legal and technology claims before external publication.", styles["BodyPlan"])]
    story += [Paragraph("Product maturity is stated conservatively. The existing web assistant and browser-dependent speech features are distinct from proposed hardware, sign-language interpretation and sign-to-text. The current platform certificate is not an accredited qualification. Accessibility conformance and inclusive user outcomes have not been independently demonstrated.", styles["BodyPlan"]), PageBreak()]
    story += [Paragraph("Executive Summary", styles["SectionTitle"])]
    for p in SECTIONS[0]["paragraphs"]:
        story.append(Paragraph(clean_paragraph(p), styles["BodyPlan"]))
    for b in SECTIONS[0]["bullets"]:
        story.append(Paragraph("• " + clean_paragraph(b), styles["BulletPlan"]))
    for chart in SECTIONS[0]["charts"]:
        story.append(Image(str(chart_path(chart)), width=168 * mm, height=73 * mm))
        story.append(Paragraph(CHARTS[chart][3], styles["CaptionPlan"]))
    story.append(PageBreak())
    story.append(Paragraph("Contents", styles["SectionTitle"]))
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle(name="TOCLevel0", fontName=PDF_FONT, fontSize=8.5, leading=12, leftIndent=5, firstLineIndent=-5, textColor=colors.HexColor(DARK))]
    story.append(toc)
    story.append(PageBreak())
    for n, item in enumerate(SECTIONS[1:], 2):
        story.append(Paragraph(f"{n:02d}  {item['title']}", styles["SectionTitle"]))
        for p in item["paragraphs"]:
            story.append(Paragraph(clean_paragraph(p), styles["BodyPlan"]))
        for b in item.get("bullets", []):
            story.append(Paragraph("• " + clean_paragraph(b), styles["BulletPlan"]))
        for table in item.get("tables", []):
            story.append(pdf_table(table, styles))
            story.append(Spacer(1, 4))
        for chart in item.get("charts", []):
            story.append(Image(str(chart_path(chart)), width=164 * mm, height=70 * mm))
            story.append(Paragraph(CHARTS[chart][3], styles["CaptionPlan"]))
        story.append(PageBreak())
    story += [Paragraph("Research and source notes", styles["SectionTitle"]), Paragraph("Sources were accessed or recorded for this draft on " + AS_OF + ". Global and all-population sources are not used as disability-specific Kenyan estimates.", styles["BodyPlan"])]
    for i, (title, url, note) in enumerate(SOURCES, 1):
        story.append(Paragraph(clean_paragraph(f"[{i}] {title}. {url}. {note}"), styles["SmallPlan"]))
    story.append(PageBreak())
    story += [Paragraph("Model assumptions and use", styles["SectionTitle"]),
              Paragraph("The accompanying workbook is editable and formula-driven. Prices and volumes are starting hypotheses to be replaced after buyer discovery. Grants and financing are excluded from earned revenue. Expected-case revenue assumes 3/6/12/20/30 institutional contract-years, 4/8/15/25/40 employer service-years and 2/4/8/12/20 cohort implementations over Years 1–5. Scenario costs are planning envelopes; they are not vendor quotes.", styles["BodyPlan"]),
              Paragraph("The proposed KES 35m financing target is intended to fund an 18-month pilot runway and reserve. Reforecast monthly cash before fundraising. A negative five-year cash balance without follow-on financing is a warning flag, not a planned operating condition.", styles["BodyPlan"]),
              Paragraph("Current product proof and open diligence", styles["SectionTitle"]),
              Paragraph("Observed in a local demo: learner job matching and explanation, accessible profile preferences, learning topics/exercises and certificate verification, CV missing-information prompts, interview feedback, business planning, employer job/candidate views, and admin moderation pages. At the time of review, frontend tests passed and the production build succeeded; the backend suite had one test error from an undefined `png` helper in the working test file. No production PostgreSQL/Docker deployment, user study, formal accessibility audit, independent security audit or paying pilot was verified.", styles["BodyPlan"])]
    PlanDoc(str(path)).multiBuild(story)


def apply_excel_style(ws):
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "B2"
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor=GREEN.lstrip("#"))
        cell.font = Font(name="Aptos", bold=True, color="FFFFFF", size=10)
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 30
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = Font(name="Aptos", size=9, color=DARK.lstrip("#"))
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if cell.row % 2 == 0:
                cell.fill = PatternFill("solid", fgColor=BG.lstrip("#"))
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        max_len = max((len(str(c.value or "")) for c in col[:30]), default=10)
        ws.column_dimensions[letter].width = min(max(max_len + 2, 13), 42)


def build_workbook(path: Path):
    wb = Workbook()
    intro = wb.active
    intro.title = "Start Here"
    intro.append(["INUA AI | Financial planning model", "Description"])
    intro.append(["Purpose", "Editable, assumption-driven planning model; not a forecast or investment offer."])
    intro.append(["Currency", "KES nominal; fees and costs are illustrative; no inflation/FX unless described."])
    intro.append(["Revenue status", "No actual revenue, signed contracts or customers were supplied."])
    intro.append(["Expected case", "3/6/12/20/30 institution contracts; 4/8/15/25/40 employer service-years; 2/4/8/12/20 cohorts in Y1–Y5."])
    intro.append(["Excluded", "Learner fees, grants as revenue, taxes, financing costs, VAT, depreciation and working-capital timing."])
    intro.append(["How to use", "Edit blue input cells on Assumptions and Drivers; formulas recalculate in Excel/LibreOffice."])
    intro.append(["Funding target", "KES 35,000,000 planning target for an 18-month pilot runway; validate with quotes and signed buyer scope."])
    assumptions = wb.create_sheet("Assumptions")
    assumptions.append(["Input", "Value", "Unit / basis"])
    rows = [
        ["Institution contract-year fee", 600000, "KES; assumption, validate with buyers"],
        ["Employer service-year fee", 250000, "KES; assumption, no jobseeker fee"],
        ["Cohort implementation fee", 500000, "KES; assumption, validate delivery scope"],
        ["Year-1 operating cost", 24090000, "KES; 21.9m core cost + 10% contingency"],
        ["Base annual operating-cost growth", 0.12, "Expected case assumption"],
        ["Year-1 initial capex", 1400000, "KES; equipment/setup assumption"],
        ["Recommended financing", 35000000, "KES; 18-month plan + reserve, not a commitment"],
        ["KNBS disability baseline", 918270, "People; Kenya 2019 census, not current TAM"],
        ["SAM filter", 0.25, "Assumption; 15–35% sensitivity, not observed reach"],
        ["Year-5 supported learner target", 2500, "Planning target, not current users"],
        ["Year-1 contingency rate", 0.10, "Assumption"],
        ["Internet-use estimate 2019", 0.2266877336, "World Bank IT.NET.USER.ZS, Kenya"],
        ["Internet-use estimate 2024", 0.3497622513, "World Bank IT.NET.USER.ZS, Kenya; not disability-disaggregated"],
    ]
    for row in rows:
        assumptions.append(row)
    for r in range(2, assumptions.max_row + 1):
        assumptions.cell(r, 2).font = Font(color="0070C0", bold=True)
    drivers = wb.create_sheet("Drivers")
    drivers.append(["Scenario", "Year", "Institution contracts", "Employer services", "Cohort implementations", "Institution fee KES", "Employer fee KES", "Cohort fee KES", "Revenue KES"])
    for scenario, d in BASE_COUNTS.items():
        for i in range(5):
            year = i + 1
            row = drivers.max_row + 1
            drivers.append([scenario, f"Y{year}", d["institutions"][i], d["employers"][i], d["cohorts"][i], "=Assumptions!$B$2", "=Assumptions!$B$3", "=Assumptions!$B$4", f"=C{row}*F{row}+D{row}*G{row}+E{row}*H{row}"])
    pnl = wb.create_sheet("P&L Scenarios")
    pnl.append(["Scenario", "Year", "Revenue KES", "Operating cost KES", "Operating result KES", "Operating margin"])
    row_index = 2
    for scenario, d in BASE_COUNTS.items():
        for i in range(5):
            driver_row = 2 + list(BASE_COUNTS).index(scenario) * 5 + i
            if scenario == "Expected":
                cost = "=Assumptions!$B$5*(1+Assumptions!$B$6)^" + str(i)
            else:
                cost = d["costs"][i] * 1_000_000
            pnl.append([scenario, f"Y{i+1}", f"=Drivers!I{driver_row}", cost, f"=C{row_index}-D{row_index}", f"=IFERROR(E{row_index}/C{row_index},0)"])
            row_index += 1
    cash = wb.create_sheet("Cash Flow")
    cash.append(["Period", "Opening cash KES", "Financing KES", "Revenue KES", "Operating cost KES", "Capex KES", "Closing cash KES", "Funding signal"])
    cash.append(["Y1", 0, "=Assumptions!$B$8", "='P&L Scenarios'!C7", "='P&L Scenarios'!D7", "=Assumptions!$B$7", "=B2+C2+D2-E2-F2", '=IF(G2<0,"Raise needed","")'])
    cash.append(["Y2", "=G2", 0, "='P&L Scenarios'!C8", "='P&L Scenarios'!D8", 0, "=B3+C3+D3-E3-F3", '=IF(G3<0,"Additional financing required","")'])
    for i in range(3, 6):
        row = i + 1
        pnl_row = 7 + i - 1
        cash.append([f"Y{i}", f"=G{row-1}", 0, f"='P&L Scenarios'!C{pnl_row}", f"='P&L Scenarios'!D{pnl_row}", 0, f"=B{row}+C{row}+D{row}-E{row}-F{row}", f'=IF(G{row}<0,"Additional financing required","")'])
    market = wb.create_sheet("Market Sizing")
    market.append(["Measure", "People", "Formula / interpretation"])
    market.append(["TAM context", "=Assumptions!B9", "KNBS 2019 disability baseline; all ages and not a paying market"])
    market.append(["SAM planning case", "=B2*Assumptions!B10", "25% assumed serviceable filter; sensitivity 15–35%"])
    market.append(["Year-5 SOM target", "=Assumptions!B11", "Planning target, not actual learners"])
    market.append(["SOM as share of SAM", "=B4/B3", "Target share under assumption; not an actual market share"])
    market.append(["Internet use, Kenya 2019", "=Assumptions!B13", "World Bank all-population estimate; not disability-specific"])
    market.append(["Internet use, Kenya 2024", "=Assumptions!B14", "World Bank all-population estimate; not disability-specific"])
    funding = wb.create_sheet("Use of Funds")
    funding.append(["Use", "KES", "Share", "Basis"])
    use_rows = [
        ["Core product and engineering team", 14000000, "=B2/Assumptions!$B$8", "18-month team assumption"],
        ["Product, hosting and AI capacity", 5250000, "=B3/Assumptions!$B$8", "Cloud, model usage and product work"],
        ["Curriculum and expert review", 3500000, "=B4/Assumptions!$B$8", "Subject-matter review and content completion"],
        ["Accessibility co-design and evaluation", 3500000, "=B5/Assumptions!$B$8", "Paid disability-led research and audits"],
        ["Pilot delivery and partnerships", 3500000, "=B6/Assumptions!$B$8", "Partner setup, support and field delivery"],
        ["Privacy, legal and security", 2100000, "=B7/Assumptions!$B$8", "Counsel, privacy assessment and independent review"],
        ["Administration and equipment", 1750000, "=B8/Assumptions!$B$8", "Operations and initial capex"],
        ["Contingency", 1400000, "=B9/Assumptions!$B$8", "Reserve"],
    ]
    for row in use_rows:
        funding.append(row)
    funding.append(["Total", "=SUM(B2:B9)", "=SUM(C2:C9)", "Must equal funding target"])
    impact = wb.create_sheet("Impact KPIs")
    impact.append(["KPI", "Definition", "Baseline", "Pilot target", "Evidence / safeguard"])
    for row in [
        ["Core task completion", "Unaided completion of chosen journey", "Collect at baseline", "Agree before cohort", "Task observation; accessible consent"],
        ["Learning progression", "Topics/exams completed per enrollee", "Collect at baseline", "Agree with partner", "Do not count registration as impact"],
        ["Opportunity progression", "Applications/interviews/jobs tracked", "Not supplied", "Set with participant", "Consent and follow-up opt-out"],
        ["Business validation", "Customer interviews or first sales experiment", "Not supplied", "Set with cohort", "No claim of business income without evidence"],
        ["Agency and confidence", "User-reported control and usefulness", "Collect at baseline", "Pre-register instrument", "Accessible survey; no coercion"],
        ["Safety and inclusion", "Incidents, complaints, unmet needs", "Collect at baseline", "Zero tolerance for serious harm", "Report and remedy; disaggregate safely"],
    ]:
        impact.append(row)
    sources = wb.create_sheet("Sources")
    sources.append(["Source", "URL", "Use / limitation"])
    for row in SOURCES:
        sources.append(list(row))

    # Add a chart on the scenario P&L sheet.
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Revenue and cost by scenario"
    chart.y_axis.title = "KES"
    chart.x_axis.title = "Scenario/year rows"
    data = Reference(pnl, min_col=3, max_col=4, min_row=1, max_row=pnl.max_row)
    cats = Reference(pnl, min_col=1, max_col=2, min_row=2, max_row=pnl.max_row)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.height, chart.width = 8, 18
    pnl.add_chart(chart, "H2")

    for ws in wb.worksheets:
        apply_excel_style(ws)
    for ws_name, col in [("P&L Scenarios", 6), ("Market Sizing", 0), ("Use of Funds", 3)]:
        ws = wb[ws_name]
        if ws_name == "P&L Scenarios":
            for row in range(2, ws.max_row + 1):
                ws.cell(row, col).number_format = "0.0%"
    for row in range(2, assumptions.max_row + 1):
        if "rate" in str(assumptions.cell(row, 1).value).lower() or "filter" in str(assumptions.cell(row, 1).value).lower() or "estimate" in str(assumptions.cell(row, 1).value).lower():
            assumptions.cell(row, 2).number_format = "0.0%"
    for row in range(2, market.max_row + 1):
        if row == 5 or row in (6, 7):
            market.cell(row, 2).number_format = "0.0%"
    for row in range(2, funding.max_row + 1):
        funding.cell(row, 3).number_format = "0.0%"
    for ws in wb.worksheets:
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.calculation.calcMode = "auto"
    wb.save(path)


def build_summary(path: Path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    sec.top_margin, sec.bottom_margin = Inches(0.65), Inches(0.65)
    sec.left_margin, sec.right_margin = Inches(0.75), Inches(0.75)
    doc.styles["Normal"].font.name = "Aptos"
    doc.styles["Normal"].font.size = Pt(10)
    doc.styles["Title"].font.name = "Aptos Display"
    doc.styles["Title"].font.size = Pt(28)
    doc.styles["Title"].font.color.rgb = RGBColor.from_string(GREEN.lstrip("#"))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("INUA AI")
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor.from_string(TEAL.lstrip("#"))
    doc.add_heading("Executive Summary", 0)
    p = doc.add_paragraph("Learn. Work. Grow. On your terms.")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text in SECTIONS[0]["paragraphs"]:
        doc.add_paragraph(text)
    doc.add_heading("Proposed 18-month pilot", level=2)
    for b in [
        "Raise planning target: KES 35m, subject to cost quotes and paid-partner validation.",
        "Keep learner access free; test institution contracts, employer services and cohort delivery.",
        "Run disability-led discovery, accessibility evaluation, curriculum review and one or more paid pilots.",
        "Do not claim sign-language interpretation, talking-doll hardware, job placement outcomes or WCAG conformance."
    ]:
        doc.add_paragraph(b, style="List Bullet")
    doc.add_heading("Why now—and what must be proven", level=2)
    doc.add_paragraph("KNBS counted 918,270 persons with disabilities in the 2019 census [1]. WHO estimates 1.3 billion globally [2]. Kenya's all-population internet-use estimate was 34.98% in 2024 [3]. These establish context, not product demand. Pilot evidence must demonstrate user task success, safety, partner willingness to pay, employer vacancy quality and repeatable delivery economics.")
    doc.add_heading("Current status", level=2)
    doc.add_paragraph("INUA is an MVP with learner, employer and admin flows and a constrained AI companion. The current content files contain 72 planned course modules, of which 8 are complete. No paid customers, signed partners, accessibility user study or independently verified impact data were supplied.")
    p = doc.add_paragraph(f"Investor and partner discussion draft · {AS_OF}")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].font.color.rgb = RGBColor.from_string(GREY.lstrip("#"))
    doc.save(path)


def build_summary_pdf(path: Path):
    styles = pdf_styles()
    story = [Spacer(1, 12 * mm), Paragraph("INUA AI", styles["CoverTitle"]), Paragraph("Executive Summary", styles["SectionTitle"])]
    story.append(Paragraph("Learn. Work. Grow. On your terms.", styles["CoverSub"]))
    for p in SECTIONS[0]["paragraphs"]:
        story.append(Paragraph(clean_paragraph(p), styles["BodyPlan"]))
    story.append(Paragraph("18-month pilot recommendation", styles["SectionTitle"]))
    for bullet in [
        "Planning finance target: KES 35m, contingent on quotations and buyer validation.",
        "Keep learner access free; validate institution, employer and cohort-delivery revenue.",
        "Prove task completion and safety with disabled learners and a paying delivery partner.",
        "Do not claim sign-language interpretation, talking-doll hardware, placements or WCAG conformance."
    ]:
        story.append(Paragraph("• " + clean_paragraph(bullet), styles["BulletPlan"]))
    story.append(Paragraph("Evidence base", styles["SectionTitle"]))
    story.append(Paragraph("KNBS counted 918,270 persons with disabilities in the 2019 census [1]. WHO estimates 1.3 billion globally [2]. Kenya's all-population internet-use estimate was 34.98% in 2024 [3]. These establish context, not product demand. No paid customers, signed partners, accessibility user study or independently verified impact data were supplied.", styles["BodyPlan"]))
    story.append(Paragraph(f"Investor and partner discussion draft · Kenya · {AS_OF}", styles["CaptionPlan"]))
    PlanDoc(str(path)).build(story)


def main():
    make_all_charts()
    build_markdown()
    build_docx(ROOT / "INUA-AI-Business-Plan.docx")
    build_pdf(ROOT / "INUA-AI-Business-Plan.pdf")
    build_workbook(ROOT / "INUA-AI-Financial-Model.xlsx")
    build_summary(ROOT / "INUA-AI-Executive-Summary.docx")
    build_summary_pdf(ROOT / "INUA-AI-Executive-Summary.pdf")
    with zipfile.ZipFile(ROOT / "INUA-AI-Visualizations.zip", "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(CHART_DIR.glob("*.png")):
            zf.write(p, arcname=f"visualizations/{p.name}")
        readme = "\n".join(f"{n}: {title}. {note}" for n, (title, _, _, note) in CHARTS.items())
        zf.writestr("README.txt", readme)
    print(f"Generated {len(CHARTS)} charts and deliverables in {ROOT}")


if __name__ == "__main__":
    main()

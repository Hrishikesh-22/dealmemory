"""Realistic synthetic data: one rep (Priya Nair, Account Executive at Lumen Analytics, a
revenue-analytics SaaS), three open deals, and a playbook learned from past closed deals."""

BANK_ID = "deal-intel-priya"
BANK_MISSION = (
    "I am a deal intelligence memory for a B2B SaaS account executive. I remember every "
    "interaction in each deal: stakeholders, objections, competitors, pricing, promises and "
    "next steps, and which objection-handling tactics actually worked or failed."
)

DEALS = {
    "meridian": {
        "id": "meridian", "company": "Meridian Freight", "value": 84000, "stage": "Negotiation",
        "contacts": ["Dana Whitfield (VP Ops, champion)", "Rahul Verma (CFO)", "Tom Okafor (IT Security)"],
    },
    "brightpath": {
        "id": "brightpath", "company": "BrightPath Health", "value": 120000, "stage": "Evaluation",
        "contacts": ["Dr. Elena Ruiz (COO)", "Marcus Lee (Procurement)"],
    },
    "cobalt": {
        "id": "cobalt", "company": "Cobalt Retail Group", "value": 56000, "stage": "Discovery",
        "contacts": ["Jess Tanaka (Dir. Sales Ops)"],
    },
}

# Past calls, oldest first. Each is retained into Hindsight with its timestamp.
CALLS = {
    "meridian": [
        {"ts": "2026-10-06T10:00:00Z", "title": "Discovery call",
         "notes": "Dana Whitfield (VP Ops) said forecast accuracy is the pain: Meridian misses quarterly forecast by 18-22% because regional managers keep numbers in spreadsheets. Budget owner is the CFO, Rahul Verma. Dana wants a pilot with the Southeast region first. They currently use spreadsheets plus Salesforce reports. Timeline: decision before end of Q4."},
        {"ts": "2026-10-20T15:00:00Z", "title": "Demo + pricing",
         "notes": "Demoed forecasting dashboard to Dana and two regional managers. Dana loved the rollup view. I quoted $84k annual for 60 seats. Dana immediately said price is higher than she expected and that Rahul will push back hard on anything over $70k. I offered a 10% discount; she said discounts do not solve it, Rahul wants to see ROI in dollars. Promised to send a one-page ROI model by Friday."},
        {"ts": "2026-10-24T09:30:00Z", "title": "Follow-up: ROI model sent",
         "notes": "Sent ROI model one day late (Monday not Friday). Dana said Rahul noticed the delay and it did not help trust. Rahul replied only with the question: what is the payback period? Model showed 7 months. Rahul said he needs a customer reference in logistics before he will take it to the exec committee."},
        {"ts": "2026-11-05T14:00:00Z", "title": "Security review",
         "notes": "Tom Okafor (IT Security) raised that Lumen has SOC 2 Type I only, Meridian requires SOC 2 Type II for any vendor touching CRM data. Competitor mentioned: ForecastIQ already passed their security review and quoted $71k. Dana is still on our side but nervous. Promised to get the SOC 2 Type II audit timeline from our security team by Nov 12."},
        {"ts": "2026-11-17T11:00:00Z", "title": "Reference call with Harbor Lines",
         "notes": "Set up reference call between Rahul and the CFO of Harbor Lines (logistics customer). It went well: Harbor Lines reported 14% forecast error reduction in two quarters. Rahul warmed up, but said the SOC 2 Type II gap is still a blocker for Tom. I missed the Nov 12 SOC 2 timeline promise and only sent it on Nov 16: Type II report expected January."},
    ],
    "brightpath": [
        {"ts": "2026-10-14T13:00:00Z", "title": "Discovery call",
         "notes": "Dr. Elena Ruiz (COO) wants to cut revenue-cycle reporting time. Says her team spends 3 days each month assembling reports. Compliance is critical: HIPAA, requires a signed BAA. Marcus Lee in Procurement runs a formal 3-vendor evaluation. Competitor in the mix: Tableau-based consultancy (cheaper upfront, slow)."},
        {"ts": "2026-11-10T16:00:00Z", "title": "Procurement kickoff",
         "notes": "Marcus Lee sent a 62-question security and compliance questionnaire due Nov 30. Elena is supportive but said she does not get involved in procurement. Marcus said he prefers written answers and dislikes live demos. Pricing quoted $120k, Marcus asked for a 3-year price lock."},
    ],
    "cobalt": [
        {"ts": "2026-12-02T10:30:00Z", "title": "Intro call",
         "notes": "Jess Tanaka (Director of Sales Ops) found us via a LinkedIn post. Cobalt has 140 reps in 6 regions, struggles with territory and quota reporting. She is evaluating but has no budget approved yet and says the VP Sales, Carlos Mendes, must be convinced. She asked for a case study from retail."},
    ],
}

# Lessons from closed deals, retained under the 'playbook' tag so the agent can learn what works.
PLAYBOOK = [
    {"ts": "2026-03-12T10:00:00Z",
     "notes": "Closed-won: Northline Distribution ($92k). Price objection from the CFO was beaten by sending a dollar-denominated ROI model within 24 hours, plus a reference call with a same-industry CFO. Discounting early did NOT help; the CFO only cared about payback period."},
    {"ts": "2026-04-28T10:00:00Z",
     "notes": "Closed-lost: Apex Parcel ($70k). Lost to a competitor after we missed two promised follow-up dates. Champion told us later that the missed deadlines made the team doubt our delivery. Lesson: missed commitments kill champion trust faster than price."},
    {"ts": "2026-06-09T10:00:00Z",
     "notes": "Closed-won: Redwood Medical ($110k). Security blocker (no SOC 2 Type II yet) was resolved by offering a signed security addendum, a pen-test summary and a letter committing to Type II by a date, plus a 90-day termination-for-convenience clause. IT security signed off within a week."},
    {"ts": "2026-07-21T10:00:00Z",
     "notes": "Closed-won: Harbor Lines ($76k). Winning move against ForecastIQ: lead with integration depth (native Salesforce writeback) rather than price; ForecastIQ has only a read-only connector. Buyers cited writeback as the deciding factor."},
    {"ts": "2026-08-30T10:00:00Z",
     "notes": "Closed-won: CareBridge Clinics ($98k). Procurement-led healthcare evaluation was won by answering the security questionnaire in writing ahead of the deadline and pre-signing the BAA. The procurement lead disliked live demos; written, fast, complete answers built trust."},
    {"ts": "2026-09-15T10:00:00Z",
     "notes": "Closed-lost: Summit Retail ($48k). Went to the VP Sales cold without the champion's introduction and the deal stalled. Lesson: in retail deals, get the champion to broker the executive meeting and bring a retail case study."},
]

NEW_CALL_EXAMPLE = {
    "deal_id": "meridian",
    "title": "Call 6: exec committee prep",
    "notes": "Dana says the exec committee meets Dec 9. Rahul wants one slide with payback, the Harbor Lines reference result and a plan to close the SOC 2 Type II gap. Tom said a signed security addendum plus a committed Type II date might be acceptable.",
}

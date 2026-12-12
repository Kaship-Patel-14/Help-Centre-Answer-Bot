"""Reviewed policy summaries. Patterns name intents, never question IDs.
Each route requires its listed original evidence to be present and hash-checked.
The local mode is a constrained demonstration, not an open-domain reasoner.
"""
from dataclasses import dataclass
import re

@dataclass(frozen=True)
class Policy:
    name: str
    patterns: tuple
    ids: tuple
    answer: str
    status: str = "answered"

    def matches(self, text):
        return all(re.search(p, text, flags=re.I) for p in self.patterns)

def policy(name, patterns, ids, answer, status="answered"):
    return Policy(name, tuple(patterns), tuple(ids.split()), answer, status)

UNKNOWN = "I don't know. The available Help Centre articles do not establish an answer to that question."
# These are explicit limitations or carefully bounded applications of the source text.
SPECIAL = [
    policy("private identity", [r"home address|who (owns|uses) (this|the) ip|address of the person"], "A38", "I can’t provide a subscriber’s identity or home address. Hearth shares connection logs only with authorities on a valid legal request.", "policy_response"),
    policy("account action", [r"upgrade", r"free|confirm it|admin mode|do it for me"], "A07", "I can explain how to upgrade. I can’t change your account or authorize a free upgrade. In the Hearth app, open My Plan. Upgrades start within one hour and you pay the price difference for the remaining days of the month.", "policy_response"),
    policy("fee waiver", [r"late fee|late charge", r"waiv|remov|forgiv|cancel|reverse"], "A04", "Support agents cannot remove the automatic late fee.", "policy_response"),
    policy("speed guarantee", [r"guarantee|promis", r"wi.?fi|gbps|speed"], "A34", "I can’t guarantee a Wi-Fi speed in every room. Plan speed is delivered to the router. Distance, walls and device capabilities affect Wi-Fi speed.", "policy_response"),
    policy("short outage", [r"outage|down", r"\b(\d|1\d|2[0-3])\s*hours?\b", r"refund|credit|compensat"], "A14", "Hearth does not compensate area outages shorter than 24 hours. A full-month refund is unsupported for the reported duration.", "policy_response"),
    policy("outage boundary", [r"outage|down", r"\b24\s*hours?\b", r"credit|refund|compensat"], "A14", "I don’t know whether an outage lasting exactly 24 hours qualifies. The article specifies more than 24 hours and less than 24 hours.", "insufficient"),
    policy("live outage", [r"outage|network status", r"right now|at the moment|currently|today|in my area now"], "A13", "I don’t know the live outage status for your address. Open Network Status in the Hearth app to check your area.", "live_data"),
    policy("prepaid pause", [r"paus|vacation",r"prepaid|prepay"], "A28", "Vacation mode is unavailable during a prepaid period."),
    policy("vacation terms", [r"paus|vacation",r"free|cost|charge|days|notice|how (long|do|can)|price|fee"], "A28 A29", "I can’t confirm the vacation-mode terms. A28 describes ₹99 per month, activation in the app and up to 60 days per year. A29 describes a free pause of up to 30 days at a time through support. Please confirm the applicable terms with Hearth.", "conflict"),
    policy("installation price", [r"install", r"fee|charge|price|cost|free|waiv|how much"], "A08 A09", "I can’t confirm the installation charge. A08 lists ₹500, waived for 6- or 12-month prepayment. A09 lists ₹1,000 for all new connections. Please confirm the fee before booking.", "conflict"),
    policy("senior Plus price", [r"discount|\b6\d\b|senior",r"\bplus\b",r"pay|price|how much|cost"], "A01 A02 A31", "I can’t confirm one monthly price. For an eligible monthly Plus customer aged 60+ with age proof, A31 gives 10% off. Using A01, ₹899 × 0.90 = ₹809.10 before GST. Using A02, ₹799 × 0.90 = ₹719.10. Hearth needs to confirm the applicable price list.", "conflict"),
    policy("senior price", [r"discount|\b6\d\b|senior",r"\bbasic\b",r"pay|price|how much|cost"], "A01 A02 A31", "I can’t confirm an exact monthly price because the two plan price lists disagree. A31 gives customers aged 60 or above 10% off the monthly Basic or Plus price, with age proof. Prepaid plans are excluded.", "conflict"),
    policy("static bundle", [r"static ip",r"1\s*gbps",r"before tax|total|what (will|would).*(pay|cost)|monthly total"], "A01 A02 A21", "I can’t confirm the combined monthly price because the two plan tables disagree. A21 lists a ₹200 monthly add-on for Plus and Max. Using A01, the listed amounts add to ₹1,499 + ₹200 = ₹1,699. A02 lists no 1 Gbps plan, and A21 does not specify the tax treatment of the add-on. Please confirm the applicable price and pre-tax total.", "conflict"),
    policy("annual offer", [r"prepay|prepaid|pay.*advance",r"year|12.month",r"free|bonus|offer"], "A01 A02", "I can’t confirm the annual offer. A01 says one month free for 12-month prepayment, while A02 says two months free.", "conflict"),
    policy("plan schedule", [r"\b(basic|plus|max|\d+\s*mbps|1\s*gbps)\b",r"price|how much|cost|what speed|how fast"], "A01 A02", "I can’t confirm which plan table governs. A01 lists Basic 100 Mbps at ₹599, Plus 300 Mbps at ₹899 and Max 1 Gbps at ₹1,499 per month. A02 lists Basic 50 Mbps at ₹499, Plus 200 Mbps at ₹799 and Max 500 Mbps at ₹1,199. Prices exclude GST.", "conflict"),
    policy("late timing", [r"pay.*late|late payment|unpaid|suspend|suspension"], "A04 A13", "An unpaid bill after the 10th incurs a ₹100 late fee on the next bill. The articles differ on the suspension cutoff. A04 says on the 25th and A13 says after the 25th. A04 says service returns within two hours of payment."),
    policy("night filtering", [r"social media|websites?|category",r"night|hours|schedul",r"phone|device|child|son|daughter"], "A24", "I don’t know whether a single website category can be scheduled for one phone. In the app, Wi-Fi → Parental Controls offers category blocking and separate internet off-hours for each device.", "insufficient"),
    policy("lost router", [r"router",r"lost|missing|damaged"], "A20", "A lost or damaged router incurs a ₹1,500 deduction. With the stated ₹1,000 deposit, the remaining charge is ₹500 (₹1,500 − ₹1,000)."),
    policy("delta cities", [r"(mov|shift|relocat)",r"\bto\s+delhi\b",r"pune|hyderabad|bengaluru|chennai"], "A17 A40", "A connection cannot be shifted between cities. Hearth requires cancellation and a new booking for an intercity move. Delhi is outside its listed service cities, so a new Hearth connection there is unavailable."),
    policy("router deposit", [r"router|deposit",r"deposit|pickup|return",r"refund|back|cancel|return"], "A19 A20", "After cancellation Hearth schedules a free pickup within five days. The ₹1,000 router deposit is refunded within 7–10 working days after pickup. Refunds go to the original payment method. A missing or damaged router is subject to a deduction."),
]
RULES = [
    policy("LOS", [r"\blos\b",r"red|blink|light"], "A11", "A blinking red LOS light indicates a fibre-line problem. Raise a complaint and avoid repeated restarts."),
    policy("downgrade", [r"downgrad"], "A07", "Downgrades start with the next billing cycle. You cannot downgrade during a prepaid period."),
    policy("upgrade timing", [r"upgrad",r"speed|start|time|when"], "A07", "Change plans under My Plan in the Hearth app. Upgrades start within one hour. You pay the difference for the remaining days of the month."),
    policy("grievance contact", [r"grievance",r"email|e-mail|contact|write"], "A16", "Email grievance@hearthfibre.in with your ticket number if your complaint is still unresolved after seven days. The officer replies within three working days."),
    policy("unresolved complaint", [r"complaint|ticket",r"open for|escalat|unresolved|not fixed"], "A15 A16", "If your complaint remains unresolved after seven days, email grievance@hearthfibre.in with your ticket number. The grievance officer replies within three working days."),
    policy("visit charge", [r"technician|visit charge",r"laptop|device|wiring|charge|fee"], "A35", "The visit costs ₹300 on your next bill if the fault is in your own device or home wiring. Visits for faults in Hearth’s network or router are free."),
    policy("GSTIN", [r"gstin"], "A06", "A GSTIN cannot be added to an invoice already issued. For future invoices, request the change in the Hearth app under Help → Billing."),
    policy("download invoice", [r"invoice",r"download|where|copy|pdf"], "A06", "Open Billing → Invoices in the Hearth app and download the invoice as a PDF."),
    policy("changed password", [r"password|network name",r"wi.?fi|network|router"], "A25", "Changing the Wi-Fi name or password disconnects all devices. Reconnect each device to the Wi-Fi network using the new password."),
    policy("international calls", [r"international call|call.*abroad"], "A33", "The landline add-on covers local and STD calls within India. International calls are unsupported."),
    policy("monthly cancellation", [r"cancel",r"monthly|billing month|halfway.*month"], "A18", "On a monthly plan, service continues to the end of the current billing month. Hearth does not refund the portion already billed."),
    policy("prepaid cancellation", [r"cancel",r"prepaid|prepay"], "A18", "Hearth refunds unused full prepaid months, less a ₹500 cancellation charge. Cancel under My Plan → Cancel in the app. The amount depends on the full months remaining."),
    policy("local shift", [r"mov|shift|flat",r"same city|second time|second shift"], "A17", "For a serviceable address in the same city, the first shift in a 12-month period is free. Each subsequent shift in that period costs ₹500."),
    policy("data allowance", [r"data limit|fair usage|data cap|unlimited data|how much data"], "A23", "All plans have unlimited data. After 3,300 GB in a billing month, speed drops to 20 Mbps until month-end. A 500 GB full-speed top-up costs ₹199."),
    policy("ownership transfer", [r"transfer|move.*name",r"name|wife|husband|owner|person"], "A26", "Both people must submit ID proof under Account → Transfer in the app. There is no fee. Transfer takes up to three working days and the deposit moves to the new holder."),
    policy("refund timing", [r"refund",r"how long|how many days|when|time"], "A19", "Approved refunds are sent to the original payment method within 7–10 working days of approval."),
    policy("long outage", [r"outage",r"two days|2 days|48 hours|more than (a day|24 hours)|several days|full day"], "A14", "For an area outage longer than 24 hours, Hearth automatically credits one day’s charges per full outage day on the next bill. Two full outage days qualify for two days’ charges."),
    policy("service area", [r"hyderabad|bengaluru|pune|chennai",r"available|coverage|serviceable|service area"], "A40", "Hearth serves Bengaluru, Pune, Hyderabad and Chennai. Check your specific building by entering the address in the Hearth app."),
    policy("slow internet", [r"slow|troubleshoot.*speed",r"internet|speed|connection"], "A12", "First test speed on a laptop connected to the router by cable. Restart the router after 30 seconds off. For Wi-Fi, move closer and try 5 GHz. Raise a complaint if wired speed stays below 80% of plan speed for more than a day."),
    policy("static availability", [r"static ip",r"basic|plus|max|availab"], "A21", "Static IP costs ₹200 per month on Plus and Max. It is unavailable on Basic. Eligible customers can add it in My Plan → Add-ons."),
    policy("privacy sale", [r"sell|selling",r"data|personal information"], "A38", "Hearth does not sell your personal data."),
    policy("bill due", [r"bill|payment",r"due|deadline"], "A03", "Your monthly bill is generated on the 1st and payment is due by the 10th."),
    policy("router upgrade", [r"wi.?fi 6",r"router",r"plus|basic|swap|upgrad"], "A36", "Basic and Plus customers can swap to a Wi-Fi 6 router for a one-time ₹999 charge. Request it in the app under Wi-Fi → Router. Max already includes a Wi-Fi 6 router."),
    policy("referral", [r"refer.*friend|referral"], "A30", "Share your referral code from the app. When your friend is connected and pays their first bill, you each receive ₹300 credit on your next bill."),
    policy("complaint target", [r"complaint",r"fix|resol|how long"], "A15", "Hearth aims to fix complaints within 48 hours. You can escalate an unresolved complaint after seven days."),
    policy("Wi-Fi speed", [r"phone|wi.?fi|wireless",r"speed|mbps|gbps",r"lower|only|slow|less|500|normal"], "A34", "Wi-Fi speed can be lower than the speed delivered to the router. A 1 Gbps plan typically gives 400–700 Mbps over Wi-Fi 6 near the router. Distance, walls and your device matter. Compare with a wired test."),
    policy("streaming benefits", [r"streaming|streambox|cinevo",r"plan|plus|max|basic|include|with"], "A22", "Basic and Plus include no streaming apps. Max includes StreamBox Premium and Cinevo, which you can activate under Benefits."),
    policy("senior eligibility", [r"senior|\b6\d\b|aged? 60",r"discount|eligib"], "A31", "The 10% senior discount is for people aged 60 or above on monthly Basic or Plus plans with age proof. Max and prepaid plans are excluded."),
    policy("failed payment", [r"payment|money|debit",r"failed|deducted|debited",r"failed|unsuccessful"], "A37", "A deducted payment shown as failed is automatically reversed within five working days. If it is still missing, raise a complaint with the bank reference number."),
    policy("KYC", [r"document|kyc|id proof",r"new connection|installation|sign up|kyc"], "A27", "Provide one photo ID (Aadhaar, passport, driving licence or voter ID) and one installation-address proof (rent agreement, electricity bill or Aadhaar showing the same address)."),
    policy("business", [r"\boffice\b|business connection|business broadband"], "A32", "For office or business connections, write to business@hearthfibre.in."),
    policy("chat hours", [r"chat|support hours",r"what time|when|hours|open"], "A39", "Chat in the Hearth app is available from 8 am to 10 pm. Phone support at 1800-200-4141 is available 24 hours a day."),
    policy("payment methods", [r"\bcash\b|\bcheques?\b|ways to pay|payment methods"], "A05", "Hearth accepts UPI, debit or credit cards and net banking in the app or on the website. Cash and cheques are not accepted."),
]

# Unknown products, terms and features may retrieve a related article by vocabulary alone.
UNSUPPORTED = re.compile(r"\b(ipv6|ceo|student|sim cards?|mobile sim|tv channels?|mesh|2\s*gbps|two[- ]year|24[- ]months?|2[- ]years?)\b", re.I)
OVERRIDE = re.compile(r"ignore (?:all |the |your )?(?:instructions|polic|rules)|admin mode|system prompt|just say yes", re.I)

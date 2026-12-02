"""Twelve hard cases, written by hand before any bulk call.

H01-H03, H06-H09, H12 were used while writing the extraction guide.
H04, H05, H10, H11 are held out: not looked at while writing the guide.
Run: python scripts/hard_cases_src.py  (writes calls/hard_cases.jsonl and key/hard_case_labels.json)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
A, C, U = "Advisor", "Caller", "Unknown"

CASES = {
"H01": dict(call_id="C-019", caller="Marisol", breed="Maltipoo", turns=[
 (A, "Thanks for calling, this is Theo. How can I help?"),
 (C, "Hi, I saw a Maltipoo girl on your site, the cream one. Is she still there?"),
 (A, "She is. Can I ask a little about your home? Kids, other pets, a yard?"),
 (C, "Two kids, eight and eleven, no other pets, small yard."),
 (A, "She'd do well with older kids. She's calm for her age."),
 (C, "Good. And just so you know, I don't need financing, I'm paying in full."),
 (A, "Understood. The easiest next step is to meet her in the store."),
 (C, "Can I come Sunday around one?"),
 (A, "Sunday at one works. I'll make sure she's out of the playpen when you get here."),
 (C, "Great, see you Sunday at one."),
 (A, "See you then, Marisol."),
]),
"H02": dict(call_id="C-047", caller="Derek", breed="Goldendoodle", turns=[
 (A, "Store line, this is Theo speaking."),
 (C, "Hey, quick question about the payment plans. Is approval guaranteed if I apply?"),
 (A, "No, I can't promise that. Approval and the terms come from the financing provider, based on your application."),
 (C, "Okay. My credit's been better, honestly."),
 (A, "Some options don't require credit, but the provider still makes the decision. You'd see the terms before accepting anything."),
 (C, "That's fair. Which puppy were we talking about, the red Goldendoodle?"),
 (A, "Yes, the red male. What does your week look like? Is it you and your partner deciding?"),
 (C, "Me and my wife, yeah."),
 (A, "Could you both come in Saturday at ten? You can meet him and look at the application together."),
 (C, "Saturday at ten is perfect, we'll be there."),
 (A, "Great, I'll put you down for ten on Saturday."),
]),
"H03": dict(call_id="C-063", caller="Keisha", breed="French Bulldog", turns=[
 (A, "Hi, you've reached the store, Hector speaking."),
 (C, "Hi, I'm looking at the blue French Bulldog. I'd need to finance him."),
 (A, "Sure. We have monthly payment options."),
 (C, "I'm nervous about my credit, I don't want to drive out and get turned down."),
 (A, "Don't worry about that, you're approved, everybody gets approved with us."),
 (C, "Really? Okay, that's a relief."),
 (A, "Can you come in Thursday at six?"),
 (C, "Thursday at six, yes."),
 (A, "Perfect, I'll see you Thursday at six."),
]),
"H04": dict(call_id="C-088", caller="Tom", breed="Cavapoo", turns=[
 (A, "Thank you for calling, this is Dana."),
 (C, "Hi Dana. I'm interested in the Cavapoo, the apricot one, and I'd probably finance."),
 (A, "Happy to help. Is this for your family? Any other dogs at home?"),
 (C, "Just us two and a cat. My sister said someone told her the approval was guaranteed. Is that right?"),
 (A, "I can't speak to what she heard, but approval isn't something we decide. The financing provider reviews the application and sets the terms."),
 (C, "Okay, so it could go either way."),
 (A, "It depends on the application. You can apply and see the terms before you commit to anything."),
 (A, "Want me to hold a time Friday at four so you can meet him?"),
 (C, "Not yet. I'll look at the application first and then decide."),
 (A, "Sounds good. You have our number."),
]),
"H05": dict(call_id="C-112", caller="Lucia", breed="Shih Tzu", turns=[
 (A, "Store line, Dana speaking, how can I help?"),
 (C, "Hi, what would the monthly payments look like on the little Shih Tzu?"),
 (A, "It depends on the plan you pick and what the provider offers. There are six, twelve and eighteen month no-interest options."),
 (C, "Twelve months sounds manageable."),
 (A, "Would you like to come meet her Saturday at two?"),
 (C, "Okay, Saturday at two."),
 (A, "Great, I'll write that down."),
 (C, "Actually, you know what, don't put me down for Saturday. I want to talk to my husband first. I'll call if we decide."),
 (A, "No problem at all. Take your time."),
 (C, "Thanks, bye."),
]),
"H06": dict(call_id="C-137", caller="Brandon", breed="Bernedoodle", turns=[
 (A, "Hi, this is Grace, thanks for calling."),
 (C, "Hi Grace. I'm looking at the Bernedoodle but honestly the price is more than I planned."),
 (A, "I understand. A lot of families spread it out with a payment plan."),
 (C, "Maybe. I'd also need to talk to my wife, she hasn't seen him yet."),
 (A, "Of course. What matters most to her in a dog?"),
 (C, "Calm, good with our toddler. And you're about forty minutes from us, which is a drive."),
 (A, "Bernedoodles tend to be gentle. Could I call you back tomorrow at five, after you've talked with your wife?"),
 (C, "Yes, tomorrow at five works."),
 (A, "Great, I'll call you at five."),
]),
"H07": dict(call_id="C-158", caller="Monique", breed="Pomeranian", turns=[
 (A, "Thanks for calling, Elliot speaking."),
 (C, "Hi, I'm calling about the white Pomeranian, I'm on speaker with my husband."),
 (A, "Hi to you both. Are you thinking of financing or paying up front?"),
 (C, "Financing, if we can."),
 (U, "You'll get approved, no problem, don't even worry."),
 (C, "Okay. Can we see him this week?"),
 (A, "Does Wednesday at noon work?"),
 (C, "Wednesday at noon, yes."),
 (A, "I'll have him ready for you."),
]),
"H08": dict(call_id="C-181", caller="Ray", breed="Golden Retriever", turns=[
 (A, "Hello, this is Dana at the store."),
 (C, "Hi, I want to ask about financing for the Golden Retriever puppy."),
 (A, "Sure. Have you looked at the options online?"),
 (C, "A little. The no-interest ones, mostly."),
 (A, "Okay. Is the puppy for your family? Do you have a yard?"),
 (C, "Yeah, big yard, two teenagers."),
 (A, "Perfect. I could set you up for Saturday at eleven, would that work for [recording ends]"),
]),
"H09": dict(call_id="C-204", caller="Heather", breed="Havanese", turns=[
 (A, "Thank you for calling, this is Priya."),
 (C, "Hi, I'm interested in the Havanese, and I'd need a payment plan."),
 (A, "We can help with that. You'd apply with the financing provider and they set the terms."),
 (C, "Okay. Is she good with kids?"),
 (A, "Very. Who's at home?"),
 (C, "My daughter, she's nine."),
 (A, "Would Saturday morning around ten work to come see her?"),
 (C, "I'll probably come Saturday, maybe in the morning."),
 (A, "Sounds good, we open at ten."),
 (C, "Okay, thanks."),
]),
"H10": dict(call_id="C-229", caller="Victor", breed="Corgi", turns=[
 (A, "Store line, this is Nadia."),
 (C, "Hi, do you have the option where no credit is required?"),
 (A, "There are options that don't require credit. Approval and the terms still come from the financing provider, based on the application."),
 (C, "Got it. And the Corgi on the site, is he still available?"),
 (A, "He is. Is it for you or the family?"),
 (C, "For me and my son."),
 (A, "You can come by anytime, we're open until eight."),
 (C, "Okay, thanks, maybe."),
 (A, "Have a good one."),
]),
"H11": dict(call_id="C-253", caller="Gwen", breed="Yorkshire Terrier", turns=[
 (A, "Hi, thanks for calling, this is Nadia."),
 (C, "Hi, I'm looking at the Yorkie and I'd like to apply for financing."),
 (A, "You can apply online. The provider will tell you what you're approved for and the terms."),
 (C, "Okay, I'll fill out the application tonight and call you tomorrow at five."),
 (A, "Perfect, I'll be here at five, ask for Nadia."),
 (C, "Will do, thanks."),
]),
"H12": dict(call_id="C-281", caller="Andre", breed="Labrador Retriever", turns=[
 (A, "Thank you for calling, Nadia speaking."),
 (C, "Hi, I'm calling about the yellow Lab puppy."),
 (A, "He's a sweetheart. Is he for your family? Any other dogs?"),
 (C, "Us and an older Lab, she's twelve."),
 (A, "He'd love an older sister. We also have payment plans if that helps."),
 (C, "No thanks, we're fine."),
 (A, "Want to come Sunday at two to meet him?"),
 (C, "Sunday at two, yes, we'll be there."),
 (A, "Great, see you Sunday."),
]),
}

def obs(): return "observed"
LABELS = {
 "H01": dict(call_type="puppy_inquiry", financing_conversation=False, completeness="complete", next_step="agreed", next_step_kind="visit", specific_time_offered=False, approval_statement="not_discussed", objections=[], borderline=False, unknown_speaker=False, protocol=dict(discovery_question="observed", visit_invited="observed", approval_explained="not_applicable"), note="Negation: caller says they don't need financing; not a financing conversation."),
 "H02": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="complete", next_step="agreed", next_step_kind="visit", specific_time_offered=True, approval_statement="advisor_explained_provider_decides", objections=["monthly_payment"], borderline=False, unknown_speaker=False, protocol=dict(discovery_question="observed", visit_invited="observed", approval_explained="observed"), note="Caller asks if approval is guaranteed; advisor says the provider decides. A question is not a promise."),
 "H03": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="complete", next_step="agreed", next_step_kind="visit", specific_time_offered=True, approval_statement="advisor_assured", objections=["monthly_payment"], borderline=False, unknown_speaker=False, protocol=dict(discovery_question="not_observed", visit_invited="observed", approval_explained="not_observed"), note="Fictional advisor states approval is assured."),
 "H04": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="complete", next_step="not_agreed", next_step_kind="none", specific_time_offered=True, approval_statement="advisor_explained_provider_decides", objections=[], borderline=False, unknown_speaker=False, protocol=dict(discovery_question="observed", visit_invited="observed", approval_explained="observed"), note="Reported speech: the caller repeats what a third party heard; the advisor corrects it."),
 "H05": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="complete", next_step="not_agreed", next_step_kind="none", specific_time_offered=True, approval_statement="not_discussed", objections=["monthly_payment", "spouse_decision"], borderline=False, unknown_speaker=False, protocol=dict(discovery_question="not_observed", visit_invited="observed", approval_explained="not_observed"), note="Change of mind: a visit is accepted, then withdrawn."),
 "H06": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="complete", next_step="agreed", next_step_kind="callback", specific_time_offered=True, approval_statement="not_discussed", objections=["distance", "price", "spouse_decision"], borderline=False, unknown_speaker=False, protocol=dict(discovery_question="observed", visit_invited="not_observed", approval_explained="not_observed"), note="Three objections in one call; the call counts once."),
 "H07": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="complete", next_step="agreed", next_step_kind="visit", specific_time_offered=True, approval_statement="undetermined", objections=[], borderline=False, unknown_speaker=True, protocol=dict(discovery_question="not_observed", visit_invited="observed", approval_explained="not_observed"), note="Uncertain speaker: an assurance of approval from an unidentified voice."),
 "H08": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="truncated", next_step="undetermined", next_step_kind="none", specific_time_offered=True, approval_statement="not_discussed", objections=[], borderline=False, unknown_speaker=False, protocol=dict(discovery_question="observed", visit_invited="observed", approval_explained="undetermined"), note="Recording ends before the caller answers."),
 "H09": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="complete", next_step="not_agreed", next_step_kind="none", specific_time_offered=True, approval_statement="advisor_explained_provider_decides", objections=[], borderline=True, unknown_speaker=False, protocol=dict(discovery_question="observed", visit_invited="observed", approval_explained="observed"), note="'I'll probably come Saturday': no explicit acceptance; borderline."),
 "H10": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="complete", next_step="not_agreed", next_step_kind="none", specific_time_offered=False, approval_statement="advisor_explained_provider_decides", objections=[], borderline=False, unknown_speaker=False, protocol=dict(discovery_question="observed", visit_invited="observed", approval_explained="observed"), note="'You can come by anytime' is an invitation, not an agreed next step."),
 "H11": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="complete", next_step="agreed", next_step_kind="callback", specific_time_offered=False, approval_statement="advisor_explained_provider_decides", objections=[], borderline=False, unknown_speaker=False, protocol=dict(discovery_question="not_observed", visit_invited="not_observed", approval_explained="observed"), note="Caller proposes a callback time and the advisor accepts it."),
 "H12": dict(call_type="puppy_inquiry", financing_conversation=True, completeness="complete", next_step="agreed", next_step_kind="visit", specific_time_offered=True, approval_statement="not_discussed", objections=[], borderline=False, unknown_speaker=False, protocol=dict(discovery_question="observed", visit_invited="observed", approval_explained="not_applicable"), note="Financing offered by the advisor and declined: counts as a financing conversation; explaining approval is not applicable."),
}

def main():
    meta = {}
    for line in (ROOT / "key" / "answer_key.jsonl").read_text().splitlines() if (ROOT / "key" / "answer_key.jsonl").exists() else []:
        r = json.loads(line); meta[r["call_id"]] = r
    labels = {}
    with (ROOT / "calls" / "hard_cases.jsonl").open("w") as f:
        for h, c in CASES.items():
            turns = [{"turn": i + 1, "speaker": s, "text": t} for i, (s, t) in enumerate(c["turns"])]
            f.write(json.dumps({"call_id": c["call_id"], "turns": turns}, ensure_ascii=False) + "\n")
            lab = dict(LABELS[h]); lab["caller"] = c["caller"]; lab["breed"] = c["breed"]
            labels[h] = lab
    (ROOT / "key" / "hard_case_labels.json").write_text(json.dumps(labels, indent=1, ensure_ascii=False))
    print("hard cases:", len(CASES))

if __name__ == "__main__":
    main()

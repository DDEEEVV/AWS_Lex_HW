"""Offline Lex v1 exercise with illustrative input rules."""
from decimal import Decimal, InvalidOperation


### Dialog Actions Helper Functions ###
def get_slots(intent_request):
    """
    Fetch all the slots and their values from the current intent.
    """
    return intent_request["currentIntent"]["slots"]


def elicit_slot(session_attributes, intent_name, slots, slot_to_elicit, message):
    """
    Defines an elicit slot type response.
    """

    return {
        "sessionAttributes": session_attributes,
        "dialogAction": {
            "type": "ElicitSlot",
            "intentName": intent_name,
            "slots": slots,
            "slotToElicit": slot_to_elicit,
            "message": message,
        },
    }


def delegate(session_attributes, slots):
    """
    Defines a delegate slot type response.
    """

    return {
        "sessionAttributes": session_attributes,
        "dialogAction": {"type": "Delegate", "slots": slots},
    }


def close(session_attributes, fulfillment_state, message):
    """
    Defines a close slot type response.
    """

    response = {
        "sessionAttributes": session_attributes,
        "dialogAction": {
            "type": "Close",
            "fulfillmentState": fulfillment_state,
            "message": message,
        },
    }

    return response


### Intents Handlers ###
def recommend_portfolio(intent_request):
    """
    Performs dialog management and fulfillment for recommending a portfolio.
    """

    slots = dict(get_slots(intent_request))
    session = intent_request.get("sessionAttributes") or {}
    name = intent_request["currentIntent"]["name"]
    examples = {"Low": "lower variability", "Medium": "moderate variability",
                "High": "higher variability"}
    try:
        age = int(slots.get("age") or 0)
    except (ValueError, TypeError):
        age = 0
    try:
        amount = Decimal(str(slots.get("investmentAmount")))
    except InvalidOperation:
        amount = Decimal(0)
    checks = [
        ("firstName", bool(str(slots.get("firstName") or "").strip()), "Enter a first name."),
        ("age", 1 <= age <= 65, "Enter an age from 1 to 65 for this exercise."),
        ("investmentAmount", amount.is_finite() and amount >= 5000,
         "The sample minimum is $5,000."),
        ("riskLevel", slots.get("riskLevel") in examples, "Choose Low, Medium or High."),
    ]
    for key, valid, message in checks:
        if not valid:
            slots[key] = None
            return elicit_slot(session, name, slots, key,
                               {"contentType":"PlainText", "content":message})
    if intent_request["invocationSource"] == "DialogCodeHook":
        return delegate(session, slots)
    scenario = examples[slots["riskLevel"]]
    return close(session, "Fulfilled", {"contentType":"PlainText",
                  "content":f"Your selected sample portfolio illustrates {scenario}."})


### Intents Dispatcher ###
def dispatch(intent_request):
    """
    Called when the user specifies an intent for this bot.
    """

    intent_name = intent_request["currentIntent"]["name"]

    # Dispatch to bot's intent handlers
    if intent_name == "RecommendPortfolio":
        return recommend_portfolio(intent_request)

    raise Exception("Intent with name " + intent_name + " not supported")


### Main Handler ###
def lambda_handler(event, context):
    """
    Route the incoming request based on intent.
    The JSON body of the request is provided in the event slot.
    """

    return dispatch(event)

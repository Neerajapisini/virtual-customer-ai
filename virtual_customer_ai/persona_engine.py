import random
from faker import Faker

fake = Faker()

OCCUPATIONS = ["software", "software engineer", "business owner", "teacher", "homemaker"]
INTERESTS = ["technology", "shopping", "education", "finance", "healthcare"]
BUDGETS = ["low", "medium", "high"]

def generate_persona():
    occupation = random.choice(OCCUPATIONS)
    persona = {
        "name": fake.first_name() + "_" + str(random.randint(100, 999)),
        "age": random.randint(18, 60),
        "occupation": occupation,
        "interests": random.choice(INTERESTS),
        "budget": random.choice(BUDGETS),
    }
    return generate_behavior(persona)

def generate_behavior(persona):
    if persona["occupation"] == "student":
        behavior = "Price Conscious"
    elif persona["occupation"] in ["software", "software engineer"]:
        behavior = "Technology Focused"
    elif persona["occupation"] == "business owner":
        behavior = "Value Focused"
    else:
        behavior = "Convenience Focused"
    persona["behavior"] = behavior
    return persona

def generate_psychology():
    return {
        "risk_taking": random.choice(["low", "medium", "high"]),
        "price_sensitivity": random.choice(["low", "medium", "high"]),
        "brand_loyalty": random.choice(["low", "medium", "high"]),
        "technology_adoption": random.choice(["low", "medium", "high"]),
    }

def generate_answer(question, persona, product):
    behavior = persona["behavior"]
    if behavior == "Price Conscious":
        answer = f"I would consider {product} if the price is affordable and discounts are available."
    elif behavior == "Technology Focused":
        answer = f"I expect {product} to offer useful modern features and a smooth digital experience."
    elif behavior == "Value Focused":
        answer = f"I would choose {product} if its quality and long-term value justify the price."
    else:
        answer = f"I prefer {product} to be simple, reliable, and convenient to use."
    return {"user": persona["name"], "question": question, "answer": answer}

def rate_features(persona, features):
    results = []
    for feature in features:
        f = feature.lower()
        if persona["behavior"] == "Price Conscious":
            rating = random.randint(4, 5) if any(x in f for x in ["discount", "free", "price", "offer"]) else random.randint(2, 4)
        elif persona["behavior"] == "Technology Focused":
            rating = random.randint(4, 5) if any(x in f for x in ["ai", "technology", "smart", "digital"]) else random.randint(2, 4)
        elif persona["behavior"] == "Value Focused":
            rating = random.randint(4, 5) if any(x in f for x in ["quality", "durable", "reliable", "warranty"]) else random.randint(2, 4)
        else:
            rating = random.randint(4, 5) if any(x in f for x in ["easy", "simple", "delivery", "support"]) else random.randint(2, 4)
        results.append({"user": persona["name"], "feature": feature, "rating": rating})
    return results

def simulate_journey(persona):
    journey = ["Open Product Page", "Explore Product", "Read Details"]
    if persona["budget"] == "low":
        journey.append("Check Discounts")
    if persona["interests"] == "technology":
        journey.append("Read Product Reviews")
    if persona["budget"] == "high":
        journey.append("Explore Premium Options")
    journey += ["Compare Alternatives", "Add to Cart", "Checkout", "Share Feedback"]
    return journey

class UserMemory:
    def __init__(self):
        self.memory = []
    def add_memory(self, question, answer):
        self.memory.append({"question": question, "answer": answer})
    def show_memory(self):
        return self.memory

def run_research(product, features, number_of_users, question):
    personas, interviews, feedback, journeys = [], [], [], []
    for _ in range(number_of_users):
        p = generate_persona()
        p["psychology"] = generate_psychology()
        personas.append(p)
        interviews.append(generate_answer(question, p, product))
        feedback.extend(rate_features(p, features))
        journeys.append({"user": p["name"], "journey": simulate_journey(p)})
    return personas, interviews, feedback, journeys


import json
from pathlib import Path

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification



# 1. MODEL CONFIGURATION

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "Emotion_Model"

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

tokenizer = AutoTokenizer.from_pretrained(str(MODEL_PATH))

model = AutoModelForSequenceClassification.from_pretrained(
    str(MODEL_PATH)
)

model.to(DEVICE)
model.eval()

with open(MODEL_PATH / "emotion_labels.json", "r", encoding="utf-8") as file:
    emotion_names = json.load(file)


# 2. FLOWER DATABASE


flower_database = [
    {
        "name": "Pink Roses",
        "emotions": ["love", "gratitude", "admiration"],
        "recipients": ["mother", "sister", "friend", "partner"],
        "occasions": ["thank_you", "birthday", "graduation"],
        "meaning": "Appreciation, gratitude and affection"
    },
    {
        "name": "Red Roses",
        "emotions": ["love", "desire"],
        "recipients": ["partner"],
        "occasions": ["anniversary", "birthday"],
        "meaning": "Deep love and passion"
    },
    {
        "name": "Sunflowers",
        "emotions": ["joy", "excitement", "optimism"],
        "recipients": ["friend", "sister", "mother"],
        "occasions": ["birthday", "graduation", "celebration"],
        "meaning": "Happiness, warmth and positivity"
    },
    {
        "name": "Orchids",
        "emotions": ["admiration", "pride", "love"],
        "recipients": ["mother", "sister", "friend"],
        "occasions": ["graduation", "thank_you", "birthday"],
        "meaning": "Elegance, admiration and beauty"
    },
    {
        "name": "White Tulips",
        "emotions": ["remorse", "sadness", "gratitude"],
        "recipients": ["mother", "friend", "sister"],
        "occasions": ["apology", "thank_you"],
        "meaning": "Sincerity, peace and forgiveness"
    },
    {
        "name": "White Lilies",
        "emotions": ["sadness", "caring"],
        "recipients": ["mother", "friend"],
        "occasions": ["sympathy", "comfort"],
        "meaning": "Sympathy, comfort and respect"
    },
    {
        "name": "Yellow Tulips",
        "emotions": ["joy", "optimism"],
        "recipients": ["friend", "sister", "mother"],
        "occasions": ["birthday", "celebration"],
        "meaning": "Cheerfulness, hope and friendship"
    },
    {
        "name": "Pink Carnations",
        "emotions": ["caring", "love", "gratitude"],
        "recipients": ["mother", "sister"],
        "occasions": ["thank_you", "birthday"],
        "meaning": "Gratitude, care and affection"
    }
]



# 3. EMOTION PRIORITIES


flower_emotion_priority = {
    "Pink Roses": {
        "primary": ["gratitude", "love"],
        "secondary": ["admiration"]
    },
    "Pink Carnations": {
        "primary": ["caring", "love"],
        "secondary": ["gratitude"]
    },
    "Yellow Tulips": {
        "primary": ["joy", "optimism"],
        "secondary": ["gratitude"]
    },
    "White Lilies": {
        "primary": ["sadness"],
        "secondary": ["caring"]
    },
    "Orchids": {
        "primary": ["admiration", "pride"],
        "secondary": ["love"]
    },
    "Sunflowers": {
        "primary": ["joy", "excitement"],
        "secondary": ["optimism"]
    }
}



# 4. EMOTION DETECTION

def predict_emotions(message):

    inputs = tokenizer(
        message,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )

    inputs = {key: value.to(DEVICE) for key, value in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)

    probabilities = torch.sigmoid(outputs.logits)[0]

    results = {
        emotion_names[i]: float(probabilities[i])
        for i in range(len(emotion_names))
    }

    return sorted(
        results.items(),
        key=lambda item: item[1],
        reverse=True
    )


#flower recommendation function

def recommend_smart_flowers_v2(
    message,
    recipient,
    occasion,
    threshold=0.5
):

    detected_emotions = predict_emotions(message)

    emotion_scores = {
        emotion: score
        for emotion, score in detected_emotions
        if score >= threshold
    }

    recommendations = []

    for flower in flower_database:

        name = flower["name"]

        priorities = flower_emotion_priority.get(
            name,
            {"primary": [], "secondary": []}
        )

        primary_score = max(
            [emotion_scores.get(e, 0) for e in priorities["primary"]],
            default=0
        )

        secondary_score = max(
            [emotion_scores.get(e, 0) for e in priorities["secondary"]],
            default=0
        )

        recipient_score = 1.0 if recipient in flower["recipients"] else 0.0

        occasion_score = 1.0 if occasion in flower["occasions"] else 0.0

        final_score = (
            primary_score * 0.50
            + secondary_score * 0.25
            + recipient_score * 0.15
            + occasion_score * 0.10
        )

        recommendations.append({
            "flower": name,
            "meaning": flower["meaning"],
            "final_score": final_score
        })

    recommendations.sort(
        key=lambda item: item["final_score"],
        reverse=True
    )

    return recommendations

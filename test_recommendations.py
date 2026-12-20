from gift_engine import (
    predict_emotions,
    recommend_smart_flowers_v2
)

message = "My mother is sick and I want to make her feel better."

print("\n1. INPUT MESSAGE")
print(message)

print("\n2. DETECTED EMOTIONS")
emotions = predict_emotions(message)

for emotion, score in emotions[:10]:
    print(f"{emotion:15} : {score * 100:.2f}%")

print("\n3. FLOWER RECOMMENDATIONS")
results = recommend_smart_flowers_v2(
    message=message,
    recipient="mother",
    occasion="comfort",
    threshold=0.2
)

for item in results[:5]:
    print(
        item["flower"],
        "-",
        round(item["final_score"] * 100, 2),
        "%"
    )
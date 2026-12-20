from gift_engine import predict_emotions

message = "I just wanted to say thank you for being such a wonderful friend. Your support means the world to me, and I truly appreciate everything you do. You always know how to make me smile, and I feel so lucky to have you in my life. Thank you for being there through thick and thin, and for always believing in me. You are an amazing person, and I am grateful for your friendship every single day."

results = predict_emotions(message)

print("\nDETECTED EMOTIONS:")

for emotion, score in results[:5]:
    print(f"{emotion}: {score * 100:.2f}%")
#python3 test_ai.py
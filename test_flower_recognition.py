
from PIL import Image
from flower_recognition import predict_flower

image = Image.open("lily.jpg")

results = predict_flower(image, top_k=3)

print("FLOWER RECOGNITION RESULTS")
print("--------------------------")

for item in results:
    print(
        f"{item['flower']}: "
        f"{item['confidence']:.2f}%"
    )

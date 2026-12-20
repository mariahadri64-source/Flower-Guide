
from PIL import Image
import torch

from flower_recognition import (
    model,
    class_names,
    transform,
    DEVICE
)

image = Image.open("sunflowers.jpg").convert("RGB")

image_tensor = transform(image).unsqueeze(0).to(DEVICE)

with torch.no_grad():
    outputs = model(image_tensor)
    probabilities = torch.softmax(outputs, dim=1)[0]

# Find the Sunflower class
sunflower_indices = [
    i for i, name in enumerate(class_names)
    if "sunflower" in name.lower()
]

print("\nSUNFLOWER CLASS CHECK")
print("-" * 40)

if not sunflower_indices:
    print("Sunflower class was not found!")
else:
    for index in sunflower_indices:
        score = probabilities[index].item() * 100

        rank = (
            (probabilities > probabilities[index]).sum().item()
            + 1
        )

        print("Class:", class_names[index])
        print("Rank:", rank, "out of", len(class_names))
        print(f"Score: {score:.2f}%")

print("\nTOP 10 PREDICTIONS")
print("-" * 40)

top_scores, top_indices = torch.topk(probabilities, 10)

for score, index in zip(top_scores, top_indices):
    print(
        f"{class_names[index.item()]:30}"
        f"{score.item() * 100:.2f}%"
    )

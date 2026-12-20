
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F

from PIL import Image, ImageOps
from torchvision import models, transforms



# 1. MODEL CONFIGURATION

BASE_DIR = Path(__file__).parent

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "flower_mobilenetv3_full_finetuned.pth"
)

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)



# 2. IMAGE TRANSFORMATION


image_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])



# 3. LOAD TRAINED MODEL

def load_flower_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model file not found: {MODEL_PATH}"
        )

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=False
    )

    model = models.mobilenet_v3_small(weights=None)

    num_features = model.classifier[3].in_features

    model.classifier[3] = nn.Linear(
        num_features,
        checkpoint["num_classes"]
    )

    model.load_state_dict(checkpoint["model_state_dict"])

    class_names = checkpoint["class_names"]

    model = model.to(DEVICE)
    model.eval()

    return model, class_names



# 4. FLOWER PREDICTION


def predict_flower(image, top_k=3):

    model, class_names = load_flower_model()

    image = ImageOps.exif_transpose(image).convert("RGB")

    image_tensor = image_transform(image)
    image_tensor = image_tensor.unsqueeze(0).to(DEVICE)

    with torch.no_grad():

        outputs = model(image_tensor)

        probabilities = F.softmax(outputs, dim=1)[0]

        top_probs, top_indices = torch.topk(
            probabilities,
            min(top_k, len(class_names))
        )

    results = []

    for probability, index in zip(top_probs, top_indices):

        results.append({
            "flower": class_names[index.item()],
            "confidence": probability.item() * 100
        })

    return results

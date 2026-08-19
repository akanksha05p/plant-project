import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

# Load model only once
model = load_model("model/plant_model.keras")

# Class names
class_names = [
    "Pepper Bacterial Spot",
    "Pepper Healthy",
    "Potato Early Blight",
    "Potato Late Blight",
    "Potato Healthy",
    "Tomato Bacterial Spot",
    "Tomato Early Blight",
    "Tomato Late Blight",
    "Tomato Leaf Mold",
    "Tomato Septoria Leaf Spot",
    "Tomato Spider Mites",
    "Tomato Target Spot",
    "Tomato Yellow Leaf Curl Virus",
    "Tomato Mosaic Virus",
    "Tomato Healthy"
]

# Recommendations
recommendations = {
    "Pepper Bacterial Spot":
        "Remove infected leaves and avoid overhead watering. Use proper plant hygiene.",

    "Pepper Healthy":
        "The pepper plant appears healthy. Continue regular watering, sunlight and proper care.",

    "Potato Early Blight":
        "Remove infected leaves and improve air circulation. Avoid watering the leaves directly.",

    "Potato Late Blight":
        "Remove infected plant parts immediately and avoid excess moisture. Use appropriate fungicide if required.",

    "Potato Healthy":
        "The potato plant appears healthy. Continue regular monitoring and proper plant care.",

    "Tomato Bacterial Spot":
        "Remove infected leaves and fruits. Avoid overhead irrigation and maintain good plant hygiene.",

    "Tomato Early Blight":
        "Remove infected leaves and improve air circulation. Avoid watering foliage directly.",

    "Tomato Late Blight":
        "Remove affected leaves and fruits immediately. Keep foliage dry and use suitable disease control methods.",

    "Tomato Leaf Mold":
        "Improve ventilation and reduce humidity. Remove infected leaves and avoid excessive watering.",

    "Tomato Septoria Leaf Spot":
        "Remove infected leaves and keep the plant area clean. Avoid overhead watering.",

    "Tomato Spider Mites":
        "Inspect the underside of leaves and wash the plant with water. Use appropriate pest control if necessary.",

    "Tomato Target Spot":
        "Remove infected leaves and improve air circulation. Avoid excess moisture on leaves.",

    "Tomato Yellow Leaf Curl Virus":
        "Remove severely infected plants and control whiteflies, which can spread the virus.",

    "Tomato Mosaic Virus":
        "Remove infected plants and disinfect gardening tools. Avoid handling healthy plants after infected plants.",

    "Tomato Healthy":
        "The tomato plant appears healthy. Continue regular watering, sunlight and plant care."
}


def predict_disease(img_path):

    # Load image
    img = image.load_img(img_path, target_size=(224, 224))

    img_array = image.img_to_array(img)

    img_array = np.expand_dims(img_array, axis=0)

    img_array = img_array / 255.0

    # Predict
    prediction = model.predict(img_array, verbose=0)

    predicted_class = class_names[np.argmax(prediction)]

    confidence = round(
        float(np.max(prediction) * 100),
        2
    )

    # Get recommendation
    recommendation = recommendations.get(
        predicted_class,
        "Please consult an agricultural expert for proper treatment."
    )

    return predicted_class, confidence, recommendation


# Run only when this file is executed directly
if __name__ == "__main__":

    disease, confidence, recommendation = predict_disease("test.jpg")

    print("Prediction :", disease)
    print("Confidence :", confidence, "%")
    print("Recommendation :", recommendation)
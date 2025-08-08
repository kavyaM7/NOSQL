from flask import Flask, request, jsonify
from pymongo import MongoClient
import pandas as pd
import numpy as np
import pickle
import os
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import confusion_matrix
from sklearn.preprocessing import LabelEncoder

app = Flask(__name__)
client = MongoClient("mongodb://localhost:27017/")
db = client["MRECWAI"]
data_col = db["CropData"]
metrics_col = db["ModelMetrics"]
predictions_col = db["Predictions"]

label_info = {
    0: {"crop": "rice", "fertilizer": "Urea"},
    1: {"crop": "wheat", "fertilizer": "DAP"},
    2: {"crop": "maize", "fertilizer": "MOP"},
    3: {"crop": "cotton", "fertilizer": "Ammonium Sulphate"},
    4: {"crop": "sugarcane", "fertilizer": "Super Phosphate"},
    5: {"crop": "millet", "fertilizer": "Potash"},
    6: {"crop": "barley", "fertilizer": "Zinc Sulphate"},
    7: {"crop": "soybean", "fertilizer": "Urea"},
    8: {"crop": "groundnut", "fertilizer": "Gypsum"},
    9: {"crop": "sunflower", "fertilizer": "MOP"},
    10: {"crop": "banana", "fertilizer": "Urea"},
    11: {"crop": "apple", "fertilizer": "Calcium Nitrate"},
    12: {"crop": "grapes", "fertilizer": "DAP"},
    13: {"crop": "mango", "fertilizer": "Cow Manure"},
    14: {"crop": "papaya", "fertilizer": "FYM"},
    15: {"crop": "chickpea", "fertilizer": "NPK"},
    16: {"crop": "pomegranate", "fertilizer": "Ammonium Nitrate"},
    17: {"crop": "onion", "fertilizer": "Bone Meal"},
    18: {"crop": "tomato", "fertilizer": "Vermicompost"},
    19: {"crop": "potato", "fertilizer": "NPK 10-26-26"}
}

@app.route('/')
def home():
    return jsonify({"message": "Welcome to ML + MongoDB Flask API"})

@app.route('/upload_csv', methods=['POST'])
def upload_csv():
    file = request.files.get('file')
    if not file:
        return jsonify({"error":"No file uploaded"}),400
    df = pd.read_csv(file)
    df_records = df.to_dict(orient='records')
    data_col.delete_many({})
    data_col.insert_many(df_records)
    df.to_csv("crop_recommendation.csv", index=False)
    return jsonify({"message": "CSV uploaded and stored", "records": len(df_records)})

@app.route('/getData', methods=['GET'])
def getallData():
    result = []
    for da in data_col.find():
        da['_id'] = str(da['_id'])  
        result.append(da)
    return jsonify(result)

@app.route('/train', methods=['GET'])
def train_model():
    try:
        if not os.path.exists("crop_recommendation.csv"):
            return jsonify({"error": "CSV file not uploaded yet"}), 404

        data = pd.read_csv("crop_recommendation.csv")
        label_encoder = LabelEncoder()
        data['label'] = label_encoder.fit_transform(data['label'])

        X = data.drop('label', axis=1)
        y = data['label']

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, random_state=2)

        logreg = LogisticRegression(solver='lbfgs', C=1.5, max_iter=300)
        logreg.fit(X_train, y_train)

        y_pred = logreg.predict(X_test)

        try:
            CM = confusion_matrix(y_test, y_pred)
            TP = CM[0][0]
            FP = CM[0][1] if CM.shape[1] > 1 else 0
            FN = CM[1][0] if CM.shape[0] > 1 else 0
            TN = CM[1][1] if CM.shape[0] > 1 and CM.shape[1] > 1 else 0
        except Exception:
            return jsonify({"error": "Confusion matrix computation failed"}), 500

        with open("model.pkl", "wb") as f:
            pickle.dump(logreg, f)

        accuracy = logreg.score(X_test, y_test)
        precision = TP / (TP + FP) if (TP + FP) != 0 else 0
        sensitivity = TP / (TP + FN) if (TP + FN) != 0 else 0
        specificity = TN / (TN + FP) if (TN + FP) != 0 else 0

        metrics_col.delete_many({})
        metrics_col.insert_one({
            "model": "Logistic Regression",
            "TP": int(TP), "FP" : int(FP),
            "FN": int(FN), "TN": int(TN),
            "accuracy": accuracy,
            "precision": precision,
            "sensitivity": sensitivity,
            "specificity": specificity
        })

        return jsonify({
            "message": "Model trained successfully",
            "confusion_matrix": CM.tolist(),
            "TP": int(TP), "FP": int(FP), "FN": int(FN), "TN": int(TN),
            "accuracy": accuracy,
            "precision": precision,
            "sensitivity": sensitivity,
            "specificity": specificity
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/getModelData', methods=['GET'])
def getModelData():
    result = []
    for da in metrics_col.find():
        da['_id'] = str(da['_id'])
        result.append(da)
    return jsonify(result)
@app.route('/predict',methods=['GET'])
def predict():
    input_data=request.get_json()
    excepted_fields = ['N','K','P','temp','hum','ph','rain']
    if not all(field in input_data for field in excepted_fields):
        return jsonify({"error":"Missing fields in JSON input"}),400
    features = np.array([[input_data[field] for field  in excepted_fields]])
    if not os.path.exists("lr.pickle"):
        return jsonify({"error":"Model not trained yet"}), 500
    model = pickle.load(open("lr.pickle","rb"))
    prediction = int(model.predict(features)[0])
    crop_info = label_info.get(prediction,{"crop":"UNKNOWN","fertilizer":"UNKNOWN"})
    mongo_data = input_data.copy()
    mongo_data['predicted_crop']=prediction
    mongo_data['crop']=crop_info['crop']
    mongo_data['recommended_fertilizer']=crop_info['fertilizer']
    result = predictions_col.insert_one(mongo_data)
    return jsonify({"predicted_label": prediction,
        "predicted_crop": crop_info['crop'],
        "recommended_fertilizer": crop_info['fertilizer'],
        "mongo_id":str(result.inserted_id),
        "input":input_data
    })
      
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report

import joblib

df = pd.read_csv('dataset_carsbot.csv')
X = df.drop('Clase', axis=1)
y = df['Clase']

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

modelo = MLPClassifier(hidden_layer_sizes=(16, 16), max_iter=1000, random_state=42)
print("Entrenando red neuronal para CarsBot...")
modelo.fit(X_train, y_train)

print("\n--- RESULTADOS ---")
print(classification_report(y_test, modelo.predict(X_test)))

joblib.dump(modelo, 'modelo_carsbot.pkl')
joblib.dump(scaler, 'escalador_carsbot.pkl')
print("\n¡Listo! Guardados 'modelo_carsbot.pkl' y 'escalador_carsbot.pkl'")
from flask import Flask, render_template, request, redirect, url_for, jsonify
import pandas as pd
import numpy as np
from tensorflow.keras.models import load_model

app = Flask(__name__, static_url_path='/static')

model = load_model('best_model.h5', compile=False)

FEATURES = [
'TnP_PerProto',
'N_IN_Conn_P_DstIP',
'AR_P_Proto_P_DstIP',
'dur',
'mean',
'max',
'TnBPSrcIP',
'TnP_PSrcIP',
'sum',
'TnBPDstIP'
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():

    try:
        if 'file' in request.files and request.files['file'].filename != '':
            file = request.files['file']
            df = pd.read_csv(file)

            # Validasi kolom
            if not all(col in df.columns for col in FEATURES):
                return jsonify({
                    'error': f'Kolom CSV harus: {FEATURES}'
                })

            df_selected = df[FEATURES]

            # Prediksi
            preds = model.predict(df_selected.values)
            preds = preds.flatten().tolist()

            return jsonify({
                'data': [{
                    'type': 'multiple',
                    'prediction': preds,
                    'data': df_selected.to_dict(orient='records'),
                    'model': 'Deep Learning (Proposed)'
                }]
            })

        input_data = []

        for feature in FEATURES:
            value = request.form.get(feature)

            if value is None or value == '':
                return jsonify({
                    'error': f'Input {feature} tidak boleh kosong'
                })

            input_data.append(float(value))

        input_array = np.array([input_data])

        # Prediksi
        pred = model.predict(input_array)
        result = float(pred[0][0])

        return jsonify({
            'data': [{
                'type': 'single',
                'prediction': result,
                'model': 'Deep Learning (Proposed)'
            }]
        })

    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
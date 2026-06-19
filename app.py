from flask import Flask, render_template, request, session

app = Flask(__name__)
app.secret_key = "agroai_secret"


@app.route('/')
def home():
    return render_template("index.html")


@app.route('/predict', methods=['POST'])
def predict():

    season = request.form.get('season')
    soil = request.form.get('soil')
    water = request.form.get('water')

    land = float(request.form.get('land', 0))
    investment = float(request.form.get('investment', 0))

    # ---------------- CROP LOGIC ----------------
    if season == "Kharif":
        crop = "Cotton"
        base_income_per_acre = 45000
    elif season == "Rabi":
        crop = "Wheat"
        base_income_per_acre = 40000
    else:
        crop = "Maize"
        base_income_per_acre = 35000

    # ---------------- SOIL ----------------
    if soil == "Black":
        soil_factor = 1.2
    elif soil == "Red":
        soil_factor = 1.0
    elif soil == "Clay":
        soil_factor = 0.9
    else:
        soil_factor = 0.8

    # ---------------- RISK ----------------
    if water == "Low":
        risk = "High Risk"
        risk_percent = 0.6
    elif water == "Medium":
        risk = "Medium Risk"
        risk_percent = 0.3
    else:
        risk = "Low Risk"
        risk_percent = 0.1

    riskscore = int(risk_percent * 100)

    # ---------------- PROFIT ----------------
    profit = base_income_per_acre * land * soil_factor
    profit = min(profit, 500000)

    # ---------------- LOSS ----------------
    loss = profit * risk_percent

    # ---------------- FINAL ----------------
    net_profit = profit - loss - investment
    roi = (net_profit / investment) * 100 if investment > 0 else 0

    # ---------------- STORE DATA FOR ANALYSIS PAGE ----------------
    session['profit'] = profit
    session['loss'] = loss
    session['investment'] = investment
    session['riskscore'] = riskscore

    return render_template(
        "result.html",
        crop=crop,
        profit=round(profit, 2),
        loss=round(loss, 2),
        investment=round(investment, 2),
        net_profit=round(net_profit, 2),
        roi=round(roi, 2),
        risk=risk,
        riskscore=riskscore
    )


@app.route('/analysis')
def analysis():

    return render_template(
        "analysis.html",
        profit=session.get('profit', 0),
        loss=session.get('loss', 0),
        investment=session.get('investment', 0),
        riskscore=session.get('riskscore', 0)
    )


if __name__ == "__main__":
    app.run(debug=True)
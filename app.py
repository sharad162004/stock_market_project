from flask import Flask, render_template, request
import yfinance as yf
from datetime import date, timedelta
import matplotlib.pyplot as plt
import io
import base64

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    stock = "AAPL"

    if request.method == "POST":
        stock = request.form.get("stock")

    today = date.today()
    start_date = today - timedelta(days=360)

    data = yf.download(stock, start=start_date, end=today, progress=False)

    
    if not data.empty:
        data.columns = data.columns.get_level_values(0)

    
    if data.empty:
        return render_template("index.html", plot_url=None, stock=stock, table_data=None)

    
    table_data = data.tail(10).reset_index()

    # Create graph
    plt.figure(figsize=(10, 5))
    plt.plot(data.index, data['Close'], label="Close Price")
    plt.title(f"{stock} Closing Price")
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.legend()
    plt.grid(True)

    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    plot_url = base64.b64encode(img.getvalue()).decode()
    plt.close()

    return render_template(
        "index.html",
        plot_url=plot_url,
        stock=stock,
        table_data=table_data.to_dict(orient="records")   
    )


if __name__ == "__main__":
    app.run(debug=True)
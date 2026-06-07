from flask import Flask, request, jsonify
import pickle
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)

# Load Model
model = pickle.load(
    open("spam_model.pkl", "rb")
)

# Load Vectorizer
vectorizer = pickle.load(
    open("vectorizer.pkl", "rb")
)


def send_email(receiver_email, result):

    sender_email = "saketh.peri.nexii@gmail.com"

    # Google App Password
    password = "gooj mklt ufcb lyyz"

    body = f"""
Hello,

The submitted email has been classified as:

{result}

Regards,
Email Spam Detection System
"""

    msg = MIMEText(body)

    msg["Subject"] = "Email Classification Result"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    try:

        server = smtplib.SMTP(
            "smtp.gmail.com",
            587
        )

        server.starttls()

        server.login(
            sender_email,
            password
        )

        server.send_message(msg)

        server.quit()

        print("Email sent successfully")

    except Exception as e:

        print(
            "Failed to send email:",
            str(e)
        )


@app.route("/predict", methods=["POST"])
def predict():

    try:

        data = request.get_json()

        email_content = data["email"]

        receiver_email = data["receiver_email"]

        # Convert email text into TF-IDF vector
        email_vector = vectorizer.transform(
            [email_content]
        )

        # Predict
        prediction = model.predict(
            email_vector
        )

        result = (
            "Spam"
            if prediction[0] == 1
            else "Not Spam"
        )

        # Send Email
        send_email(
            receiver_email,
            result
        )

        return jsonify({
            "status": "success",
            "prediction": result,
            "email_sent_to": receiver_email
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
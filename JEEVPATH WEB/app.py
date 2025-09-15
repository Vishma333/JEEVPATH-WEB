import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'a_default_weak_secret_key_change_me'

EMAIL_SENDER = "jeevpathclinicfeedback@gmail.com"
EMAIL_PASSWORD = "cxql jaje jmph vqyf"
EMAIL_RECEIVER = "vishmapasayat003@gmail.com"


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/feedback', methods=['GET'])
def feedback_page():
    return render_template('feedback.html')

@app.route('/send_feedback', methods=['POST'])
def send_feedback():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    feedback_text = request.form.get('feedback', '').strip()
    file = request.files.get('file')

    if not name or not email or not feedback_text:
        return jsonify({'success': False, 'message': 'All fields except attachment are required.'})

  
    msg = MIMEMultipart()
    msg['From'] = EMAIL_SENDER
    msg['To'] = EMAIL_RECEIVER
    msg['Subject'] = f"Feedback from {name}"


    body = f"Name: {name}\nEmail: {email}\n\nMessage:\n{feedback_text}"
    msg.attach(MIMEText(body, 'plain'))

    temp_path = None
    if file and file.filename:
        filename = secure_filename(file.filename)
        os.makedirs("temp_uploads", exist_ok=True)
        temp_path = os.path.join("temp_uploads", filename)
        file.save(temp_path)

        with open(temp_path, "rb") as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f'attachment; filename={filename}')
        msg.attach(part)

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        return jsonify({'success': True, 'message': 'Feedback sent successfully!'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True)

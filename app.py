import os
from io import BytesIO

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = "encrypted_files"
KEY_FILE = "secret.key"
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.secret_key = "change-this"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH


def load_key() -> bytes:
    """Load existing AES key or create a new one."""
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read(32)
    key = get_random_bytes(32)
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    return key


def encrypt_bytes(plaintext: bytes, key: bytes) -> bytes:
    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(plaintext)
    return cipher.nonce + tag + ciphertext


def decrypt_bytes(encrypted: bytes, key: bytes) -> bytes:
    nonce = encrypted[:16]
    tag = encrypted[16:32]
    ciphertext = encrypted[32:]
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    return cipher.decrypt_and_verify(ciphertext, tag)


key = load_key()


@app.route("/")
def index():
    files = []
    for name in sorted(os.listdir(app.config["UPLOAD_FOLDER"])):
        if not name.endswith(".enc"):
            continue
        files.append(
            {"original": name[:-4] if name.endswith(".enc") else name, "encrypted": name}
        )
    return render_template("index.html", files=files)


@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        flash("No file part in request")
        return redirect(url_for("index"))
    uploaded = request.files["file"]
    if uploaded.filename == "":
        flash("No file selected")
        return redirect(url_for("index"))

    filename = secure_filename(uploaded.filename)
    if not filename:
        flash("Invalid filename")
        return redirect(url_for("index"))

    encrypted = encrypt_bytes(uploaded.read(), key)
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], f"{filename}.enc")
    with open(save_path, "wb") as f:
        f.write(encrypted)

    flash(f"File '{filename}' uploaded & encrypted successfully.")
    return redirect(url_for("index"))


@app.route("/download/<path:encrypted_name>")
def download_file(encrypted_name):
    safe_name = secure_filename(encrypted_name)
    if not safe_name:
        flash("Invalid file name")
        return redirect(url_for("index"))

    file_path = os.path.join(app.config["UPLOAD_FOLDER"], safe_name)
    if not os.path.exists(file_path):
        flash("File not found")
        return redirect(url_for("index"))

    with open(file_path, "rb") as f:
        encrypted_data = f.read()

    try:
        decrypted = decrypt_bytes(encrypted_data, key)
    except Exception:
        flash("Decryption failed. File may be corrupted or key changed.")
        return redirect(url_for("index"))

    original_name = safe_name[:-4] if safe_name.endswith(".enc") else safe_name
    return send_file(
        BytesIO(decrypted),
        as_attachment=True,
        download_name=original_name,
    )


if __name__ == "__main__":
    app.run(debug=True)

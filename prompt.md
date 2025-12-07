### 1. Goal

Build a small web app that allows users to securely:

1. Upload files via a browser.
2. Store those files** ****encrypted with AES** on the server.
3. List uploaded files.
4. Download them back** ****decrypted on-the-fly**.

The main focus is on** ****correct encryption/decryption flow** and** ****secure handling of keys and files**, not on visual design.

---

### 2. Tech Stack (hard requirement)

* **Language:** Python 3
* **Framework:** Flask
* **Crypto Library:** PyCryptodome (`Crypto.Cipher.AES`,** **`Crypto.Random`)
* **Templates:** Jinja2 (Flask’s built-in templating)
* **Storage:** Local filesystem

Create a minimal installable project with** **`requirements.txt`.

---

### 3. Crypto Requirements

1. Use** ****AES-GCM** mode (for confidentiality + integrity).
2. Use a** ****256-bit key** (`32` random bytes).
3. Key management:
   * On first run, generate a key and save it as a binary file** **`secret.key` in the project root.
   * On next runs, re-use that same key by reading** **`secret.key`.
   * **Never** hard-code the key in the source code.
4. Encryption format (for each encrypted file):
   * Concatenate:** **`nonce (16 bytes) + tag (16 bytes) + ciphertext`.
5. Decryption logic:
   * Read the whole file.
   * Extract** **`nonce`,** **`tag`,** **`ciphertext` from the first 16 + 16 bytes.
   * Use AES-GCM with the same key and nonce.
   * Verify tag; if verification fails, handle cleanly (show error message).

Implement helper functions:

* `load_key() -> bytes`
* `encrypt_bytes(plaintext: bytes, key: bytes) -> bytes`
* `decrypt_bytes(encrypted: bytes, key: bytes) -> bytes`

---

### 4. Web App Functional Flow

#### 4.1 Pages & Routes

Implement these routes:

1. **`GET /` – Home Page**
   * Shows:
     * A brief description: “Secure File Sharing System – files are encrypted at rest with AES.”
     * A file upload form.
     * A table/list of existing encrypted files with download links.
   * Logic:
     * Reads the directory** **`encrypted_files/`.
     * For each file:
       * Actual stored file name:** **`<original_filename>.enc`.
       * Display two columns:
         * “Original Name” = stored file name minus** **`.enc`.
         * “Encrypted File Name” = stored file name as-is.
       * Provide a download link pointing to** **`/download/<encrypted_filename>`.
2. **`POST /upload` – Handle File Upload**
   * Expects a single file input named** **`"file"`.
   * Validations:
     * If no file in request → redirect back with flash “No file part in request”.
     * If filename is empty → redirect with flash “No file selected”.
     * Optional: limit file size to e.g. 10MB.
   * Processing steps:
     1. Sanitize filename using** **`werkzeug.utils.secure_filename`.
     2. Read file content as bytes.
     3. Encrypt the bytes using AES-GCM and the loaded key.
     4. Save encrypted bytes to** **`encrypted_files/<original_name>.enc`.
     5. Show a success flash message like:
        `File '<original_name>' uploaded & encrypted successfully.`
     6. Redirect back to** **`/`.
3. **`GET /download/<encrypted_name>` – Download & Decrypt**
   * `encrypted_name` is the encrypted file name (`<original_name>.enc`).
   * Steps:
     1. Sanitize the path with** **`secure_filename`.
     2. Check if** **`encrypted_files/<encrypted_name>` exists.
        * If not, flash “File not found” and redirect to** **`/`.
     3. Read the encrypted file bytes.
     4. Decrypt using AES-GCM and verify integrity.
        * If decryption fails (e.g. tag mismatch), flash “Decryption failed. File may be corrupted or key changed.” and redirect** **`/`.
     5. Derive original filename:
        * If name ends with** **`.enc`, strip it. Otherwise, use as-is.
     6. Send the decrypted bytes back to the browser as a download (`Content-Disposition: attachment; filename=<original_name>`). Use** **`send_file` with** **`BytesIO`.

---

### 5. File & Folder Structure

Generate this structure:

<pre class="overflow-visible!" data-start="4179" data-end="4556"><div class="contain-inline-size rounded-2xl corner-superellipse/1.1 relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre! language-text"><span><span>project_root/
│
├── app.py                 # main Flask application
├── requirements.txt       # Python dependencies
├── secret.key             # AES key (generated automatically, DO NOT commit)
├── encrypted_files/       # folder where encrypted files are stored
├── templates/
│   └── index.html         # main HTML page
└── README.md              # documentation
</span></span></code></div></div></pre>

Behavior:

* If** **`encrypted_files/` does not exist, create it on startup.
* `secret.key` is created once if not found.

---

### 6. Security Constraints & Best Practices

1. Use** **`secure_filename` for** ****all** user-uploaded filenames.
2. Add a maximum file size (`MAX_CONTENT_LENGTH` in Flask config) for uploads (e.g. 10 MB).
3. Never expose the actual AES key via any route or logs.
4. Do** ****not** store plaintext files on disk; only the encrypted version.
5. Application secret:
   * Set** **`app.secret_key` to any non-empty string (for flash messages). For production it should be random and secret, but for this task a placeholder is fine.
6. Provide clear error messages to the user without leaking low-level crypto details.

---

### 7. Template Requirements (`templates/index.html`)

* Use a very simple, clean layout.
* Must include:
  * `<h1>` with something like “Secure File Sharing System”.
  * Short explanatory text: “Upload files; they are stored encrypted and decrypted on download.”
  * An upload form:
    * `method="post"`
    * `enctype="multipart/form-data"`
    * `action="{{ url_for('upload_file') }}"`
    * `<input type="file" name="file" required />`
    * Submit button.
  * A section for flash messages:
    <pre class="overflow-visible!" data-start="5791" data-end="5999"><div class="contain-inline-size rounded-2xl corner-superellipse/1.1 relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre! language-jinja2"><span>{% with messages = get_flashed_messages() %}
      {% if messages %}
        {% for m in messages %}
          <div>{{ m }}</div>
        {% endfor %}
      {% endif %}
    {% endwith %}
    </span></code></div></div></pre>
  * A table listing files** ****if any exist**:
    * Columns: Original Name, Encrypted File, Action.
    * Rows: iterate over** **`files` passed from backend.

---

### 8. Implementation Details (Backend)

In** **`app.py`:

1. Import statements (at least):
   * `os`
   * `io.BytesIO`
   * `flask` imports:** **`Flask`,** **`render_template`,** **`request`,** **`redirect`,** **`url_for`,** **`send_file`,** **`flash`
   * `werkzeug.utils.secure_filename`
   * `Crypto.Cipher.AES`
   * `Crypto.Random.get_random_bytes`
2. Global configuration block:
   * `UPLOAD_FOLDER = "encrypted_files"`
   * `KEY_FILE = "secret.key"`
   * `MAX_CONTENT_LENGTH = 10 * 1024 * 1024` (or similar)
   * `os.makedirs(UPLOAD_FOLDER, exist_ok=True)`
   * `app = Flask(__name__)`
   * `app.secret_key = "change-this"` (placeholder)
   * `app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER`
   * `app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH`
3. `load_key()`:
   * If** **`secret.key` exists: read 32 bytes and return.
   * Else:
     * Generate 32 random bytes (`get_random_bytes(32)`).
     * Save to** **`secret.key`.
     * Return it.
4. AES helper functions:
   * `encrypt_bytes(plaintext: bytes, key: bytes) -> bytes`:
     * `cipher = AES.new(key, AES.MODE_GCM)`
     * `ciphertext, tag = cipher.encrypt_and_digest(plaintext)`
     * `return cipher.nonce + tag + ciphertext`
   * `decrypt_bytes(encrypted: bytes, key: bytes) -> bytes`:
     * `nonce = encrypted[:16]`
     * `tag = encrypted[16:32]`
     * `ciphertext = encrypted[32:]`
     * `cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)`
     * `return cipher.decrypt_and_verify(ciphertext, tag)`
5. Routes:
   * `/` (GET) →** **`index()`
   * `/upload` (POST) →** **`upload_file()`
   * `/download/<encrypted_name>` (GET) →** **`download_file(encrypted_name)`
6. App entry:
   * At bottom of file:
     <pre class="overflow-visible!" data-start="7795" data-end="7874"><div class="contain-inline-size rounded-2xl corner-superellipse/1.1 relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre! language-python"><span><span>if</span><span> __name__ == </span><span>"__main__"</span><span>:
         app.run(debug=</span><span>True</span><span>)
     </span></span></code></div></div></pre>

---

### 9. README Content (high level)

Generate a** **`README.md` that explains:

1. Project purpose (secure file sharing with AES encryption).
2. Tech stack used.
3. How to set up and run:
   * `python -m venv venv`
   * `source venv/bin/activate` (or Windows equivalent)
   * `pip install -r requirements.txt`
   * `python app.py`
   * Open** **`http://127.0.0.1:5000`
4. Basic security overview:
   * AES-256-GCM used.
   * Key stored in** **`secret.key` (not committed).
   * Files stored encrypted-at-rest in** **`encrypted_files/`.
5. How to test:
   * Upload a file.
   * Confirm encrypted** **`.enc` file exists.
   * Download and open; it should match original.

---

### 10. .gitignore

Generate a minimal** **`.gitignore` with:

<pre class="overflow-visible!" data-start="8594" data-end="8663"><div class="contain-inline-size rounded-2xl corner-superellipse/1.1 relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre! language-gitignore"><span>venv/
__pycache__/
*.pyc
encrypted_files/
secret.key
</span></code></div></div></pre>

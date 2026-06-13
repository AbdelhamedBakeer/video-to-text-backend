from flask import Flask, request, jsonify
from flask_cors import CORS
import whisper
import os
import yt_dlp

app = Flask(__name__)
CORS(app)

if not os.path.exists('uploads'):
    os.makedirs('uploads')

# تحميل الموديل
model = whisper.load_model("tiny")

# ── تحويل ملف مرفوع ──
@app.route('/transcribe', methods=['POST'])
def transcribe():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    file_path = os.path.join("uploads", file.filename)
    file.save(file_path)

    try:
        print(f"Working on: {file.filename}")
        result = model.transcribe(file_path)
        return jsonify({
            "transcription": result['text'],
            "summary": "This video discusses technical topics in AI.",
            "keywords": "AI, Software, Whisper, Flutter"
        })
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


# ── تحميل وتحويل من رابط YouTube أو TikTok ──
@app.route('/transcribe_url', methods=['POST'])
def transcribe_url():
    data = request.get_json()
    url = data.get('url', '')

    if not url:
        return jsonify({"error": "No URL provided"}), 400

    output_path = os.path.join("uploads", "downloaded_video.mp4")

    try:
        # حذف الملف القديم لو موجود
        if os.path.exists(output_path):
            os.remove(output_path)

        print(f"Downloading: {url}")

        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join("uploads", "downloaded_audio.%(ext)s"),
            'quiet': False,
            'no_warnings': False,
            'ffmpeg_location': r'C:\ffmpeg\bin',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        }

        final_path = os.path.join("uploads", "downloaded_audio.mp3")

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        if not os.path.exists(final_path):
            return jsonify({"error": "Download failed - file not found"}), 500

        print(f"Transcribing: {final_path}")
        result = model.transcribe(final_path)

        return jsonify({
            "transcription": result['text'],
            "summary": "This video discusses technical topics in AI.",
            "keywords": "AI, Software, Whisper, Flutter"
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

    finally:
        final_path = os.path.join("uploads", "downloaded_audio.mp3")
        if os.path.exists(final_path):
            os.remove(final_path)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
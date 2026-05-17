from flask import Flask, render_template, request, jsonify
import yt_dlp

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/get_video_info', methods=['POST'])
def get_video_info():
    data = request.get_json()
    video_url = data.get('url')
    
    if not video_url:
        return jsonify({'error': 'رجاءً ضع رابط صحيح!'}), 400
        
    ydl_opts = {
        'format': 'best',
        'quiet': True,
        'no_warnings': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
            title = info.get('title', 'Kordy Downloader Video')
            thumbnail = info.get('thumbnail', '')
            
            formats_list = []
            formats = info.get('formats', [])
            
            for f in formats:
                if f.get('vcodec') != 'none' and f.get('url'):
                    resolution = f.get('format_note', f.get('height'))
                    if resolution:
                        formats_list.append({
                            'quality': f"{resolution}p" if isinstance(resolution, int) else resolution,
                            'ext': f.get('ext', 'mp4'),
                            'download_url': f.get('url'),
                            'title': title
                        })
            
            if not formats_list:
                formats_list.append({
                    'quality': 'جودة تلقائية عالية',
                    'ext': info.get('ext', 'mp4'),
                    'download_url': info.get('url'),
                    'title': title
                })
                
            return jsonify({
                'title': title,
                'thumbnail': thumbnail,
                'video_url': video_url,
                'formats': formats_list
            })
            
    except Exception as e:
        print("Error:", str(e))
        return jsonify({'error': 'فشل جلب البيانات، تأكد من الرابط أو حاول لاحقاً.'}), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
from flask import Flask, request, jsonify, render_template
from openai import OpenAI
import base64
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize OpenAI client only if API key is available
api_key = os.getenv('OPENAI_API_KEY')
client = OpenAI(api_key=api_key) if api_key else None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/birds')
def birds():
    return render_template('birds.html')

@app.route('/analyze', methods=['POST'])
def analyze_face():
    try:
        if not client:
            return jsonify({'error': 'OpenAI API key not configured'}), 503

        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400

        image_file = request.files['image']

        if image_file.filename == '':
            return jsonify({'error': 'No image selected'}), 400

        # Read and encode the image
        image_data = image_file.read()
        base64_image = base64.b64encode(image_data).decode('utf-8')

        # Analyze the image using OpenAI Vision API
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": """Analyze this facial photo and provide detailed skincare recommendations.

Please assess:
1. Skin type (oily, dry, combination, normal, sensitive)
2. Visible concerns (acne, dark spots, fine lines, wrinkles, redness, dullness, large pores, uneven texture, dark circles)
3. Skin tone and texture
4. Overall skin health

Then provide:
- A detailed analysis of the skin condition
- Specific product recommendations (cleanser, toner, serum, moisturizer, sunscreen, treatments)
- A morning and evening skincare routine
- Lifestyle tips for better skin health
- Ingredients to look for and avoid

Be professional, encouraging, and detailed in your recommendations."""
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=2000
        )

        analysis = response.choices[0].message.content

        # Parse the analysis into structured data
        recommendations = {
            'analysis': analysis,
            'timestamp': response.created
        }

        return jsonify(recommendations)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    if not os.getenv('OPENAI_API_KEY'):
        print("Warning: OPENAI_API_KEY not found in environment variables")
        print("Please create a .env file with your OpenAI API key")
    app.run(debug=True, host='0.0.0.0', port=5000)

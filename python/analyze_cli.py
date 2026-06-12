import os
import sys
import json
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pipeline import AnalysisPipeline
from utils import load_image


def analyze_image(image_path):
    pipeline = AnalysisPipeline(save_intermediates=False)
    result = pipeline.run_file(image_path)
    pipeline.close()

    if 'error' in result:
        result['error'] = result['error']

    serializable = {}
    for k, v in result.items():
        try:
            json.dumps(v)
            serializable[k] = v
        except (TypeError, OverflowError):
            serializable[k] = str(v)

    return serializable


if __name__ == '__main__':
    try:
        input_data = json.loads(sys.stdin.read())
        image_path = input_data.get('image_path', '')

        if not image_path or not os.path.isfile(image_path):
            result = {'error': 'Image file not found', 'skin_score': 0, 'rating': 'Unknown',
                      'acne_score': 0, 'dark_circle_score': 0, 'skin_tone': 'Unknown'}
        else:
            result = analyze_image(image_path)

        sys.stdout.write(json.dumps(result))
    except Exception as e:
        error_result = {
            'error': str(e),
            'skin_score': 0, 'rating': 'Unknown',
            'acne_score': 0, 'dark_circle_score': 0, 'skin_tone': 'Unknown',
        }
        sys.stdout.write(json.dumps(error_result))
        traceback.print_exc(file=sys.stderr)

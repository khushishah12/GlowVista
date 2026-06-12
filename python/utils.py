import base64
import os
import cv2
import numpy as np


def load_image(input_source):
    if isinstance(input_source, str):
        if os.path.isfile(input_source):
            image = cv2.imread(input_source)
            if image is None:
                raise ValueError(f'Could not read image from path: {input_source}')
            return image
        try:
            return base64_to_image(input_source)
        except Exception:
            raise ValueError('Input must be a valid file path or base64 string')
    raise TypeError('Input must be a string (file path or base64)')


def base64_to_image(b64_string):
    if ',' in b64_string:
        b64_string = b64_string.split(',', 1)[1]
    try:
        decoded = base64.b64decode(b64_string, validate=True)
    except Exception:
        raise ValueError('Invalid base64 encoding')
    arr = np.frombuffer(decoded, dtype=np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError('Could not decode image from base64 data')
    return image


def image_to_base64(image, fmt='.jpg', quality=85):
    params = []
    if fmt == '.jpg':
        params = [cv2.IMWRITE_JPEG_QUALITY, quality]
    elif fmt == '.png':
        params = [cv2.IMWRITE_PNG_COMPRESSION, 9]
    success, buf = cv2.imencode(fmt, image, params)
    if not success:
        raise ValueError('Could not encode image')
    return base64.b64encode(buf).decode('utf-8')


def save_image(image, output_path, quality=85):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    ext = os.path.splitext(output_path)[1].lower()
    params = []
    if ext == '.jpg' or ext == '.jpeg':
        params = [cv2.IMWRITE_JPEG_QUALITY, quality]
    elif ext == '.png':
        params = [cv2.IMWRITE_PNG_COMPRESSION, 9]
    success = cv2.imwrite(output_path, image, params)
    if not success:
        raise IOError(f'Failed to save image to: {output_path}')
    return output_path


def resize_if_needed(image, max_dimension=640):
    h, w = image.shape[:2]
    if max(h, w) <= max_dimension:
        return image
    scale = max_dimension / float(max(h, w))
    new_w = int(w * scale)
    new_h = int(h * scale)
    return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)


def draw_bounding_box(image, bbox, color=(0, 255, 0), thickness=2, label=None):
    x, y, w, h = bbox
    result = image.copy()
    cv2.rectangle(result, (x, y), (x + w, y + h), color, thickness)
    if label:
        cv2.putText(result, label, (x, y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, thickness)
    return result

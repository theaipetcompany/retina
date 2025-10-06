# Facial Recognition Training API

Complete ETL pipeline for training facial recognition models via REST API with **file upload support** (drag & drop friendly).

## Overview

The training API provides a complete end-to-end pipeline:
1. **Upload**: Users upload image files directly (drag & drop supported)
2. **Extract**: Face detection and cropping using OpenCV Haar Cascade
3. **Transform**: Images processed and saved to dataset with auto-generated ID
4. **Load**: Dataset trained using LBPH Face Recognizer
5. **Serve**: Trained model (trainer.yml) hosted and downloadable

## Endpoint

### POST `/face-recognition/train`

Train a facial recognition model for a person using file uploads.

**Note**: This endpoint was previously at `/training/train`. It has been renamed to `/face-recognition/train` for clarity.

**Content-Type**: `multipart/form-data`

#### Request Form Data

- `name` (string, required): Person's name for identification
- `files` (file[], required): Multiple image files (JPG, PNG, etc.)

**Example using HTML form:**
```html
<form action="http://localhost:8000/face-recognition/train" method="post" enctype="multipart/form-data">
  <input type="text" name="name" placeholder="Enter name" required>
  <input type="file" name="files" multiple accept="image/*" required>
  <button type="submit">Train</button>
</form>
```

**Drag & Drop Support**: Yes - files can be dragged and dropped in modern browsers

#### Response (Success)

```json
{
  "success": true,
  "trainer_url": "/static/trainers/trainer_20251006_112000.yml",
  "person_id": 1,
  "faces_detected": 15,
  "faces_trained": 2,
  "message": "Successfully trained lien with 15 face samples"
}
```

**Fields:**
- `success`: Boolean indicating training success
- `trainer_url`: URL to download the trained model file
- `person_id`: Unique ID assigned to this person
- `faces_detected`: Total number of faces detected and saved
- `faces_trained`: Number of unique persons in the complete dataset
- `message`: Human-readable status message

#### Response (Failure)

```json
{
  "success": false,
  "trainer_url": null,
  "person_id": null,
  "faces_detected": 0,
  "faces_trained": 0,
  "message": "No faces detected in any of the provided images"
}
```

## ETL Pipeline Details

### 1. Extract Phase
- Decodes base64 images to OpenCV format
- Applies Haar Cascade face detection
- Crops detected face regions
- Handles multiple faces per image

### 2. Transform Phase
- Auto-generates unique person ID
- Saves cropped faces to dataset directory
- Naming convention: `User.<ID>.<index>.jpg`
- Creates/updates ID-to-name mapping

### 3. Load Phase
- Trains LBPH Face Recognizer on all dataset images
- Generates `trainer.yml` model file
- Copies model to static directory with timestamp
- Returns downloadable URL

## Dataset Management

### Person ID Assignment
- IDs are auto-incremented starting from 1
- Stored in `engines/FacialRecognition/trainer/id_mapping.txt`
- Format: `<id>,<name>` per line

### Dataset Structure
```
engines/FacialRecognition/
├── dataset/
│   ├── User.1.0.jpg
│   ├── User.1.1.jpg
│   ├── User.2.0.jpg
│   └── ...
├── trainer/
│   ├── trainer.yml        # Latest trained model
│   └── id_mapping.txt     # ID to name mapping
```

### Static Files
```
server/static/trainers/
├── trainer_20251006_112000.yml
├── trainer_20251006_113000.yml
└── ...
```

## Integration with Standalone Demo

After training via API, the model is immediately usable in the standalone demo:

```bash
# Start standalone demo
python .\core\main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720

# Press 'r' to switch to recognition mode
# The system will automatically load the latest trainer.yml
```

The face recognition system will:
1. Load `engines/FacialRecognition/trainer/trainer.yml`
2. Read ID mappings from `id_mapping.txt`
3. Recognize trained persons in real-time video

## Usage Example (Python)

```python
import requests

# Prepare files for upload
files = [
    ('files', ('photo1.jpg', open('photo1.jpg', 'rb'), 'image/jpeg')),
    ('files', ('photo2.jpg', open('photo2.jpg', 'rb'), 'image/jpeg')),
    ('files', ('photo3.jpg', open('photo3.jpg', 'rb'), 'image/jpeg')),
]

# Form data
data = {'name': 'lien'}

# Send training request with file uploads
response = requests.post(
    "http://localhost:8000/face-recognition/train",
    files=files,
    data=data
)

# Get result
result = response.json()
if result['success']:
    print(f"Training successful! Download model from:")
    print(f"http://localhost:8000{result['trainer_url']}")
else:
    print(f"Training failed: {result['message']}")
```

## Usage Example (cURL)

```bash
curl -X POST "http://localhost:8000/face-recognition/train" \
  -F "name=lien" \
  -F "files=@photo1.jpg" \
  -F "files=@photo2.jpg" \
  -F "files=@photo3.jpg"
```

## Usage Example (JavaScript - Drag & Drop)

```javascript
// Handle file drop
const dropZone = document.getElementById('dropZone');
const nameInput = document.getElementById('nameInput');

dropZone.addEventListener('drop', async (e) => {
  e.preventDefault();
  
  const formData = new FormData();
  formData.append('name', nameInput.value);
  
  // Add all dropped files
  for (const file of e.dataTransfer.files) {
    if (file.type.startsWith('image/')) {
      formData.append('files', file);
    }
  }
  
  // Upload and train
  const response = await fetch('http://localhost:8000/face-recognition/train', {
    method: 'POST',
    body: formData
  });
  
  const result = await response.json();
  if (result.success) {
    console.log('Training successful!', result);
  }
});
```

## Tips for Best Results

### Image Quality
- Use clear, well-lit photos
- Face should be visible and unobstructed
- Multiple angles recommended (front, left, right)
- Minimum 3-5 images per person

### Face Detection
- Frontal faces work best
- Avoid extreme angles or occlusions
- Ensure face is at least 30x30 pixels
- Good lighting improves detection accuracy

### Training
- More images = better accuracy
- Include variations (expressions, lighting, angles)
- Pipeline automatically handles multiple faces per image
- No duplicate detection - all faces are saved

## Error Handling

### Common Errors

**400 Bad Request - Invalid Image Data**
```json
{
  "detail": "Invalid image data: Failed to decode image"
}
```
- Check base64 encoding is correct
- Ensure images are valid JPG/PNG format

**500 Internal Server Error - Training Failed**
```json
{
  "detail": "Training pipeline failed: <error message>"
}
```
- Check server logs for detailed error information
- Verify OpenCV and dependencies are installed correctly

**No Faces Detected**
```json
{
  "success": false,
  "message": "No faces detected in any of the provided images"
}
```
- Improve image quality
- Ensure faces are clearly visible
- Try different photos with better lighting

## API Documentation

Interactive API documentation available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Architecture

The training endpoint follows clean architecture principles:

- **Schema** (`server/schemas/training.py`): Request/response models
- **Service** (`server/services/training_service.py`): Business logic and ETL pipeline
- **Router** (`server/routers/training.py`): Endpoint definition
- **Dependencies** (`server/dependencies/services.py`): Service injection

This separation ensures:
- Testability: Services can be unit tested
- Maintainability: Clear responsibility boundaries
- Reusability: Services can be used in multiple contexts
- Type Safety: Full mypy compliance
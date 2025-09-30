# Retina Computer Vision API

A Python-based computer vision API server for face recognition and real-time observation. The Retina API provides endpoints for person identification, real-time monitoring via WebSocket, and image capture functionality.

## Overview

The Retina API server exposes the following core functionalities:

- **Person Identification** (`/identify`): Identify individuals from images with confidence scoring
- **Real-time Observation** (`/observe`): WebSocket-based continuous monitoring and detection
- **Image Capture** (`/capture`): Snapshot capture from camera feeds

## API Endpoints

### POST /identify

Identifies a person from an image buffer.

**Request Body:**

```json
{
  "name": "string (optional)",
  "image": "base64-encoded-image-data"
}
```

**Response:**

```json
{
  "id": "camera1",
  "name": "Anna",
  "similarity": 0.92,
  "confidence": "high",
  "metadata": {
    "relationshipType": "friend",
    "lastSeen": "2025-01-20T14:30:00Z",
    "interactionCount": 1
  }
}
```

**cURL Example:**

```bash
curl -X POST http://localhost:6000/identify \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John",
    "image": "base64-encoded-image-data"
  }'
```

### WebSocket /observe?id=camera1

Establishes a real-time observation connection for continuous person detection.

**Connection:**

```javascript
const socket = new WebSocket('ws://localhost:6000/observe?id=camera1');
socket.onmessage = (event) => {
  console.log(JSON.parse(event.data));
};
```

**Message Format:**

```json
{
  "id": "camera1",
  "name": "Anna",
  "similarity": 0.9,
  "confidence": "high",
  "metadata": {
    "relationshipType": "friend",
    "lastSeen": "2025-01-20T14:30:00Z",
    "interactionCount": 1
  }
}
```

### POST /capture

Captures a snapshot from the specified camera.

**Request Body:**

```json
{
  "camera_id": "camera1"
}
```

**Response:**

```json
{
  "message": "Image captured successfully",
  "image": "base64-encoded-image-data",
  "timestamp": "2025-01-20T14:35:22Z"
}
```

**cURL Example:**

```bash
curl -X POST http://localhost:6000/capture \
  -H "Content-Type: application/json" \
  -d '{"camera_id": "camera1"}'
```

## Python Server Implementation

Here's how to implement the Retina API server:

```python
from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.responses import JSONResponse
import base64
import json
from datetime import datetime

app = FastAPI(title="Retina Computer Vision API")

@app.post("/identify")
async def identify_person(request: dict):
    """
    Identify a person from an image buffer.
    """
    try:
        name = request.get("name")  # optional
        image_data = request.get("image")

        if not image_data:
            raise HTTPException(status_code=400, detail="Image data is required")

        # TODO: Implement YOLO-based identification logic
        # This would integrate with your computer vision model

        return JSONResponse(content={
            "id": "camera1",
            "name": "Anna",  # or "unknown" if not recognized
            "similarity": 0.92,
            "confidence": "high",
            "metadata": {
                "relationshipType": "friend",
                "lastSeen": datetime.utcnow().isoformat() + "Z",
                "interactionCount": 1
            }
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/observe")
async def observe_websocket(websocket: WebSocket, id: str = "camera1"):
    """
    Real-time observation WebSocket endpoint.
    """
    await websocket.accept()

    try:
        while True:
            # TODO: Implement real-time detection logic
            # This would continuously process camera feed

            observation = {
                "id": id,
                "name": "Anna",
                "similarity": 0.9,
                "confidence": "high",
                "metadata": {
                    "relationshipType": "friend",
                    "lastSeen": datetime.utcnow().isoformat() + "Z",
                    "interactionCount": 1
                }
            }

            await websocket.send_text(json.dumps(observation))

    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        await websocket.close()

@app.post("/capture")
async def capture_image(request: dict):
    """
    Capture a snapshot from the specified camera.
    """
    try:
        camera_id = request.get("camera_id", "camera1")

        # TODO: Implement camera capture logic
        # This would interface with camera hardware/software

        return JSONResponse(content={
            "message": "Image captured successfully",
            "image": "base64-encoded-image-data",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=6000)
```

## Usage Examples

### Using with Python requests

```python
import requests
import base64

# Read image file
with open("person.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

# Identify person
response = requests.post("http://localhost:6000/identify", json={
    "name": "John",
    "image": image_data
})

if response.status_code == 200:
    result = response.json()
    print(f"Identified: {result['name']} (confidence: {result['confidence']})")
else:
    print(f"Error: {response.text}")
```

### Using with JavaScript/TypeScript

```javascript
// Identify person
async function identifyPerson(imageBuffer, name = null) {
  const response = await fetch('http://localhost:6000/identify', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      name: name,
      image: imageBuffer.toString('base64'),
    }),
  });

  return await response.json();
}

// Real-time observation
function startObservation(cameraId = 'camera1') {
  const socket = new WebSocket(`ws://localhost:6000/observe?id=${cameraId}`);

  socket.onmessage = (event) => {
    const observation = JSON.parse(event.data);
    console.log('Detected:', observation);

    if (observation.name === 'unknown') {
      // Handle unknown person
      console.log('Unknown person detected');
    }
  };

  return socket;
}

// Capture image
async function captureImage(cameraId = 'camera1') {
  const response = await fetch('http://localhost:6000/capture', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      camera_id: cameraId,
    }),
  });

  return await response.json();
}
```

## Response Formats

### Identification Response

```json
{
  "id": "camera1",
  "name": "Anna",
  "similarity": 0.92,
  "confidence": "high",
  "metadata": {
    "relationshipType": "friend",
    "lastSeen": "2025-01-20T14:30:00Z",
    "interactionCount": 1
  }
}
```

### Capture Response

```json
{
  "message": "Image captured successfully",
  "image": "base64-encoded-image-data",
  "timestamp": "2025-01-20T14:35:22Z"
}
```

## Integration Notes

- **YOLO Integration**: Replace the TODO sections with actual YOLO model inference
- **Camera Hardware**: Implement camera interface for `/capture` endpoint
- **Memory Storage**: Integrate with your preferred database for person data persistence
- **WebSocket Management**: Handle connection lifecycle and error recovery
- **Authentication**: Add authentication/authorization as needed

## Best Practices

1. **Handle Unknown Persons**: Always provide a fallback mechanism for unknown identifications
2. **Set Appropriate Thresholds**: Adjust confidence thresholds based on your use case
3. **Manage WebSocket Connections**: Properly handle connection lifecycle and reconnection
4. **Error Resilience**: Implement proper retry logic for network operations
5. **Image Validation**: Validate image formats and sizes before processing

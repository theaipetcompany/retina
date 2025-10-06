# Launch Standalone Demo from Web UI

## Feature Overview

You can now launch the standalone face recognition demo **directly from the web UI** with a single click!

## How It Works

### 1. **API Endpoint**
```
POST /face-recognition/start-demo
```

This endpoint launches the standalone demo in a new terminal window.

### 2. **UI Button**
The `demo_upload.html` page now includes a "Launch Camera Demo" button that calls this endpoint.

### 3. **Process Management**
- **Windows**: Opens in a new `cmd` window
- **Linux/Mac**: Runs as detached background process

## Usage

### Step 1: Start the Server
```bash
.\venv\scripts\activate
python .\run_server.py
```

### Step 2: Open Web UI
Open `demo_upload.html` in your browser

### Step 3: Click the Button
Scroll down and click **"🚀 Launch Camera Demo"**

### Step 4: Demo Starts!
A new terminal window will open with the camera feed running:
```
python .\venv\Scripts\python.exe .\core\main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720
```

## Features

### ✅ **One-Click Launch**
- No need to manually type commands
- No need to navigate to project directory
- Just click the button!

### ✅ **New Window**
- Demo runs in separate terminal window
- Won't block the web UI
- Easy to close when done

### ✅ **Automatic Configuration**
- Uses correct virtual environment Python
- Applies all necessary arguments
- Sets proper working directory

## API Details

### Request
```
POST http://localhost:8000/face-recognition/start-demo
```

No request body needed.

### Response
```json
{
  "success": true,
  "message": "Standalone demo launched successfully in new window",
  "command": "D:\\path\\to\\venv\\Scripts\\python.exe D:\\path\\to\\core\\main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720"
}
```

### Error Response
```json
{
  "detail": "Failed to launch standalone demo: <error message>"
}
```

## UI Components

### Button Styling
The button has a green gradient to differentiate it from the training button:
```css
background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
```

### Result Display
Shows success or error messages:
- ✅ Green box: Demo launched successfully
- ❌ Red box: Error launching demo

## Technical Implementation

### Backend (FastAPI)
Located in `server/routers/face_recognition_training.py`:

```python
@router.post("/start-demo", response_model=StandaloneDemoResponse)
async def start_standalone_demo():
    """Launch the standalone face recognition demo."""
    # Get paths
    project_root = Path(__file__).parent.parent.parent
    venv_python = project_root / "venv" / "Scripts" / "python.exe"
    main_script = project_root / "core" / "main.py"
    
    # Build command
    command = [
        str(venv_python),
        str(main_script),
        "--model=yolo11n_ncnn_model",
        "--source=usb0",
        "--resolution=1280x720"
    ]
    
    # Launch in new window
    subprocess.Popen(
        ["start", "cmd", "/k"] + command,
        shell=True,
        cwd=str(project_root)
    )
```

### Frontend (HTML/JavaScript)
Located in `demo_upload.html`:

```javascript
launchDemoBtn.addEventListener('click', async () => {
    const response = await fetch('http://localhost:8000/face-recognition/start-demo', {
        method: 'POST'
    });
    
    const data = await response.json();
    
    if (data.success) {
        // Show success message
        demoResult.innerHTML = `✅ ${data.message}`;
    }
});
```

## Platform Support

### Windows ✅
- Opens in new `cmd` window
- Uses `/k` flag to keep window open
- Command: `start cmd /k <command>`

### Linux/Mac ✅
- Runs as detached background process
- Output redirected to /dev/null
- Uses `start_new_session=True`

## Workflow Example

### Complete Workflow:
1. **Train faces via UI**:
   - Upload images → Train model → Get trainer.yml
   
2. **Launch demo via button**:
   - Click "Launch Camera Demo"
   - New terminal opens
   - Camera feed starts
   
3. **Test recognition**:
   - Press `r` for recognition mode
   - See your trained faces recognized in real-time!

## Troubleshooting

### Button Does Nothing
**Check**: Is the server running?
```bash
# Verify server is running
curl http://localhost:8000/health
```

### Demo Doesn't Start
**Check console**: Look for error message in the result box

**Common issues**:
- Camera not connected (usb0)
- YOLO model not found
- Virtual environment issues

### Wrong Python Version
The endpoint automatically uses the virtual environment Python:
```
venv/Scripts/python.exe
```

If this doesn't exist, check your venv setup.

### Camera Permission Denied
Make sure your camera is:
- Connected (for USB cameras)
- Not in use by another application
- Accessible by the system

## Benefits

### 🎯 **Convenience**
- No command memorization
- No terminal navigation
- One click to start

### 🚀 **Productivity**
- Train → Launch → Test workflow
- All from one web page
- Faster iteration

### 👥 **User-Friendly**
- Non-technical users can launch demo
- No command-line knowledge needed
- Visual feedback

## Future Enhancements

Potential improvements:
- **Stop Demo Button**: Kill running demo from UI
- **Status Indicator**: Show if demo is running
- **Custom Parameters**: Allow changing resolution/source from UI
- **Process List**: Show all running demos
- **Log Viewer**: See demo output in web UI

## Security Note

This feature launches system processes from a web API. In production:
- Add authentication/authorization
- Limit to localhost only
- Add rate limiting
- Validate all parameters

For local development and personal use, the current implementation is safe.

## Summary

✅ **Added endpoint**: `POST /face-recognition/start-demo`  
✅ **Added UI button**: "Launch Camera Demo"  
✅ **Platform support**: Windows, Linux, Mac  
✅ **One-click launch**: No manual commands needed  
✅ **New window**: Runs separately from web UI

**Now you can train faces via the web UI and immediately test them by clicking one button!** 🎉

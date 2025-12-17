# OCR Invoice Processing Frontend

## Overview
Interactive web frontend for the OCR Invoice Processing API with a modern, beautiful design.

## Features

✨ **Drag & Drop Upload** - Easy file uploading  
📊 **Real-time Status** - See processing progress  
🎨 **Modern Design** - Gradient backgrounds and smooth animations  
📝 **JSON Viewer** - Syntax-highlighted JSON display  
✏️ **Inline Editor** - Edit JSON data directly  
💾 **Auto-save** - Changes saved via API  
📱 **Responsive** - Works on all devices

## Files

- `index.html` - Main HTML structure
- `styles.css` - Modern CSS with animations
- `app.js` - JavaScript for API integration

## How to Use

### 1. Start the Backend API

Make sure the FastAPI server is running:
```bash
cd d:\Mapping_Posiview\POSIVIEW_OCR_PROJECT
python -m uvicorn api:app --reload
```

### 2. Open the Frontend

Simply open `index.html` in your web browser:
```bash
# Option 1: Double-click index.html

# Option 2: Open with browser
start frontend/index.html

# Option 3: Use a local server (recommended)
cd frontend
python -m http.server 8080
# Then visit: http://localhost:8080
```

### 3. Use the Application

1. **Upload Invoice**
   - Drag and drop an invoice file (PDF, PNG, JPG)
   - Or click to browse and select
   - Click "Process Invoice" button

2. **View Progress**
   - Watch real-time processing status
   - See each step complete (OCR → Mapping → Scoring)

3. **View Results**
   - JSON data displayed with syntax highlighting
   - File ID shown in badge

4. **Edit Data**
   - Click "Edit" button
   - Modify JSON in the editor
   - Click "Save Changes" to update

## API Integration

The frontend uses all three API endpoints:

### API 1: Upload & Process
```javascript
POST http://localhost:8000/api/upload-process
- Uploads file
- Processes through pipeline
- Returns file_id
```

### API 2: Get JSON
```javascript
GET http://localhost:8000/api/get-json/{file_id}
- Retrieves processed data
- Returns JSON invoice data
```

### API 3: Edit JSON
```javascript
PUT http://localhost:8000/api/edit-json/{file_id}
- Updates JSON file
- Saves changes to disk
```

## Design Features

- **Gradient Backgrounds** - Modern purple gradient
- **Card-based Layout** - Clean, organized sections
- **Smooth Animations** - Fade-ins and transitions
- **Syntax Highlighting** - Color-coded JSON
- **Loading Indicators** - Animated spinner
- **Success Notifications** - Toast messages
- **Responsive Grid** - Mobile-friendly

## Browser Compatibility

Works in all modern browsers:
- Chrome/Edge (recommended)
- Firefox
- Safari

## Troubleshooting

### CORS Errors
If you see CORS errors, make sure the FastAPI backend has CORS enabled (it should be by default in `api.py`).

### API Connection Failed
- Ensure the backend is running on `http://localhost:8000`
- Check the browser console for errors

### File Upload Fails
- Check file format (PDF, PNG, JPG supported)
- Check file size (max 10MB default)

## Customization

### Change API URL
Edit `app.js` line 2:
```javascript
const API_BASE_URL = 'http://localhost:8000';
```

### Change Colors
Edit CSS variables in `styles.css`:
```css
:root {
    --primary: #6366f1;
    --secondary: #8b5cf6;
    /* etc... */
}
```

## Next Steps

- Deploy to production server
- Add user authentication
- Add file history/list view
- Add download JSON button
- Add more export formats

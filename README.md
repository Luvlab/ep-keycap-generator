# EP-133 Keycap Generator

Pure Python STL generator for Teenage Engineering EP-133 keycaps with custom engravings. **No Blender required!**

## Features

- Generate 3D printable keycap STLs
- Custom TTF/OTF fonts
- Adjustable text size and engraving depth
- REST API for integration with web apps
- Works with bb-ep-tool-plus

## Installation

```bash
cd keycap-generator
pip install -r requirements.txt
```

## Usage

### Command Line

```bash
python keycap_generator.py
```

This generates all 20 keycaps with the configured font.

### API Server

```bash
python api.py
# or
uvicorn api:app --reload
```

Then access:
- http://localhost:8000 - Health check
- http://localhost:8000/docs - API documentation
- http://localhost:8000/fonts - List available fonts
- POST http://localhost:8000/generate - Generate keycaps

### Integration with bb-ep-tool-plus

The API is configured to accept requests from your Vercel app:

```javascript
// In your React app
const response = await fetch('https://your-api-url/generate', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    keycaps: [
      { name: '0', character: '0' },
      { name: '1', character: '1' },
      // ...
    ],
    font_name: 'digitalix.ttf'
  })
});
const blob = await response.blob();
// Download ZIP file
```

## Configuration

Edit `keycap_generator.py`:

```python
ENGRAVE_DEPTH = 0.8   # mm into the keycap
TEXT_SIZE = 10.0      # mm
KEYCAPS = [
    ("0", "0"),
    ("1", "1"),
    # ...
]
```

## Dependencies

- **numpy** - Array operations
- **trimesh** - 3D mesh operations
- **freetype-py** - Font parsing
- **shapely** - 2D geometry
- **fastapi** - REST API
- **uvicorn** - ASGI server

## Deployment

### Railway

```bash
railway init
railway up
```

### Render

1. Connect GitHub repo
2. Set build command: `pip install -r requirements.txt`
3. Set start command: `uvicorn api:app --host 0.0.0.0 --port $PORT`

## License

MIT

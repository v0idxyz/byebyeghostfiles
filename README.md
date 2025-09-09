# Fake PNG File Generator with Auto-Upload

A Python script that continuously generates 80 MB fake PNG files and automatically uploads them to ghostfiles.uk.

## Installation

1. Run the setup script:
```bash
chmod +x setup.sh
./setup.sh
```

Or install manually:
```bash
pip install -r requirements.txt
```

## Requirements

- Python 3.7+
- Chrome or Chromium browser
- Internet connection for uploads

## Usage

Run the script:
```bash
python png_generator.py
```

The script will:
- Generate fake PNG files of exactly 80 MB each
- Automatically upload them to ghostfiles.uk using a headless browser
- Display progress and upload statistics
- Clean up local files after successful upload
- Continue until you press Ctrl+C

## Features

- **Fast Generation**: Creates fake PNG files with proper PNG header
- **Auto-Upload**: Automatically uploads files to ghostfiles.uk
- **Headless Browser**: Uses Selenium with headless Chrome
- **Auto-Cleanup**: Removes local files after successful upload
- **Statistics**: Shows generation time, upload success rate, and more
- **Error Handling**: Continues running even if some uploads fail
- **No Dependencies**: Uses webdriver-manager for automatic ChromeDriver management

## Output

Files are temporarily created with names like:
- `fake_image_20241220_143022_0001.png`
- `fake_image_20241220_143025_0002.png`
- etc.

Files are automatically uploaded to ghostfiles.uk and then deleted locally.

## Statistics

The script shows:
- Files generated count
- Total data size
- Generation time per file
- Upload success/failure count
- Upload success rate percentage

## Stopping

Press `Ctrl+C` to stop the script and see final statistics.

## Troubleshooting

If uploads fail:
- Check your internet connection
- Ensure ghostfiles.uk is accessible
- The script will continue generating files even if uploads fail
- Check browser setup if you see Chrome/ChromeDriver errors

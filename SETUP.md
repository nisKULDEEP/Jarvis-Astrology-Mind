# Setup Instructions

This project uses `pyswisseph` and `flatlib` for astrological calculations. Due to compatibility issues with Python 3.13+, follow these steps:

## Installation Steps

1. **Clone and setup pyswisseph** (if not already done):
   ```bash
   git clone https://github.com/astrorigin/pyswisseph.git
   cd pyswisseph
   git submodule update --init --recursive
   cd ..
   ```

2. **Create and activate virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies in order**:
   ```bash
   # Install pyswisseph from local clone (has Python 3.13 fixes)
   pip install -e ./pyswisseph
   
   # Install flatlib without dependencies (it works with newer pyswisseph)
   pip install --no-deps flatlib
   
   # Install other requirements
   pip install fastapi uvicorn[standard] pydantic requests python-dotenv
   ```

## Verification

Test that everything works:
```bash
python -c "import swisseph as swe; print('✓ pyswisseph:', swe.version)"
python -c "import flatlib; print('✓ flatlib imported successfully')"
```

## Why This Setup?

- **pyswisseph**: The PyPI version (2.08.00-1) doesn't support Python 3.13+ due to deprecated `PyUnicode_AS_DATA` C API. The latest git version (2.10.03.2) has the fixes.
- **flatlib**: Hard-pinned to old pyswisseph version, but works fine with newer versions if installed with `--no-deps`.

## Troubleshooting

If you get build errors:
- Ensure Xcode Command Line Tools: `xcode-select --install`
- Ensure pkg-config: `brew install pkg-config`
- Check git submodules initialized: `cd pyswisseph && git submodule status`

import sys
from pathlib import Path

# Ensure ai-engine root is in sys.path
ai_engine_dir = Path(__file__).resolve().parent
if str(ai_engine_dir) not in sys.path:
    sys.path.insert(0, str(ai_engine_dir))

from app.main import main

if __name__ == '__main__':
    main()

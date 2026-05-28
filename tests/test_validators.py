import pytest
import subprocess
from pathlib import Path

def test_validate_configs_script():
    base_dir = Path(__file__).resolve().parent.parent
    script_path = base_dir / "scripts" / "validation" / "validate_configs.py"
    
    result = subprocess.run(["/usr/bin/python3", str(script_path)], capture_output=True, text=True)
    assert result.returncode == 0
    assert "All runtime configs are valid." in result.stdout

"""
Patch for transformers library to fix compatibility issues with huggingface_hub
"""
import sys
import os
import importlib.util

def patch_transformers():
    """
    Apply patch to transformers library to fix compatibility with huggingface_hub
    """
    # Find the transformers utils module
    transformers_spec = importlib.util.find_spec("transformers.utils")
    if not transformers_spec:
        print("Could not find transformers.utils module")
        return False
    
    # Get the path to the __init__.py file
    init_path = os.path.join(os.path.dirname(transformers_spec.origin), "__init__.py")
    
    if not os.path.exists(init_path):
        print(f"Could not find {init_path}")
        return False
    
    # Read the file content
    with open(init_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Check if the problematic import exists
    if "from huggingface_hub.constants import HF_HUB_DISABLE_TELEMETRY" in content:
        # Replace with a compatible import or define the constant directly
        patched_content = content.replace(
            "from huggingface_hub.constants import HF_HUB_DISABLE_TELEMETRY as DISABLE_TELEMETRY  # for backward compatibility",
            "# Patched import for compatibility\nDISABLE_TELEMETRY = False  # Default value for backward compatibility"
        )
        
        # Write the patched content back
        with open(init_path, "w", encoding="utf-8") as f:
            f.write(patched_content)
        
        print(f"Successfully patched {init_path}")
        return True
    else:
        print("Could not find the problematic import in the file")
        return False

if __name__ == "__main__":
    success = patch_transformers()
    sys.exit(0 if success else 1)

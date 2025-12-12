#!/usr/bin/env python3
"""
Quick script to fix AdamW import in the notebook
"""
import json
import sys

# Read the notebook
with open('ditto_training.ipynb', 'r', encoding='utf-8') as f:
    notebook = json.load(f)

# Find and fix the optimizer cell
fixed = False
for i, cell in enumerate(notebook['cells']):
    if cell['cell_type'] == 'code':
        source = ''.join(cell['source'])
        if '# Setup optimizer and scheduler' in source and 'from transformers import AdamW' in source:
            # Fix the import
            new_source = []
            for line in cell['source']:
                if 'from transformers import AdamW, get_linear_schedule_with_warmup' in line:
                    new_source.append('# Setup optimizer and scheduler\n')
                    new_source.append('from transformers import get_linear_schedule_with_warmup\n')
                    new_source.append('\n')
                    new_source.append('# Handle AdamW import - moved to torch.optim in newer transformers versions\n')
                    new_source.append('try:\n')
                    new_source.append('    from torch.optim import AdamW\n')
                    new_source.append('except ImportError:\n')
                    new_source.append('    from transformers import AdamW\n')
                    new_source.append('\n')
                else:
                    new_source.append(line)
            cell['source'] = new_source
            fixed = True
            print(f"✓ Fixed AdamW import in cell {i}")
            break

if fixed:
    # Write back
    with open('ditto_training.ipynb', 'w', encoding='utf-8') as f:
        json.dump(notebook, f, indent=1, ensure_ascii=False)
    print("✓ Notebook saved successfully!")
else:
    print("⚠️  Could not find the optimizer cell. Please fix manually.")
    sys.exit(1)













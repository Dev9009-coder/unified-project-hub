import os
import re

def clean_file(filepath):
    if not os.path.exists(filepath):
        return
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    new_lines = []
    for line in lines:
        if 'GEMINI_API_KEY=' in line:
            new_lines.append('GEMINI_API_KEY=your-gemini-api-key-here\n')
        elif 'GROQ_API_KEY=' in line:
            new_lines.append('GROQ_API_KEY=your-groq-api-key-here\n')
        elif 'GROK_API_KEY=' in line and 'xai-your-grok-api-key-here' not in line:
             new_lines.append('GROK_API_KEY=your-grok-api-key-here\n')
        else:
            # Also catch any remaining keys via regex just in case they are not in that exact format
            line = re.sub(r'AIzaSy[A-Za-z0-9_-]+', 'your-api-key-here', line)
            line = re.sub(r'gsk_[A-Za-z0-9_-]+', 'your-api-key-here', line)
            # Catch the "partial" ones from my previous mistakes
            line = line.replace('your-api-key-herePqzt', 'your-api-key-here')
            new_lines.append(line)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)

base_path = 'page-ui-main'
files = [
    'GEMINI_INTEGRATION_COMPLETE.md',
    'GEMINI_INTEGRATION_ANALYSIS.md',
    'FALLBACK_SYSTEM.md',
    'ANALYSIS_REPORT.md'
]

for f in files:
    clean_file(os.path.join(base_path, f))
    print(f"Cleaned {f}")

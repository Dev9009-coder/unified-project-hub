import json
try:
    import google.genai as genai_new
    print('google.genai available')
    print(json.dumps([a for a in dir(genai_new)], indent=2))
except Exception as e:
    print('google.genai import failed:', e)

try:
    import google.generativeai as genai_old
    print('\ngoogle.generativeai available')
    print(json.dumps([a for a in dir(genai_old)], indent=2))
except Exception as e:
    print('\ngoogle.generativeai import failed:', e)

'''
config/secrets.py
Credentials. NEVER commit this file to a public repository.
Add secrets.py to your .gitignore file.
'''

# LinkedIn login credentials
# If left empty, bot will use the already-logged-in browser profile
linkedin_email = ""                 # "your@email.com"
linkedin_password = ""              # "yourpassword"

# OpenAI API key — needed for AI scoring (Feature 1) and resume tailoring
# Get yours at: platform.openai.com/api-keys
openai_api_key = ""                 # "sk-..."

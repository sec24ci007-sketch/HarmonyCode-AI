import os
import requests
from google import genai

# 1. Setup - Pulling your API Key and GitHub info from the 'Vault'
api_key = os.getenv("AI_API_KEY")
github_token = os.getenv("GITHUB_TOKEN")
repo = os.getenv("GITHUB_REPOSITORY")
pr_number = os.getenv("PR_NUMBER")

# Initialize the Gemini Client
client = genai.Client(api_key=api_key)

# 2. Grab the code changes from the Pull Request
headers = {"Authorization": f"token {github_token}"}
pr_url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}"
pr_resp = requests.get(pr_url, headers=headers).json()
diff_url = pr_resp['diff_url']
diff_text = requests.get(diff_url, headers=headers).text

# 3. The "Innovative" Architect Prompt
prompt = f"""
You are a Senior Software Architect reviewing a junior developer's code. 
Review these changes for:
1. Efficiency: Are there faster or cleaner ways to do this?
2. Consistency: Does this match professional coding standards?
3. Security: Are there any obvious risks or hardcoded secrets?

Be helpful, encouraging, and use emojis! 
Code changes to review:
{diff_text}
"""

# 4. Get the AI's review
response = client.models.generate_content(model="gemini-2.0-flash", contents=prompt)

# 5. Post the review as a comment on the Pull Request
comment_url = f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments"
requests.post(comment_url, headers=headers, json={"body": f"### 🤖 HarmonyCode AI Review\n\n{response.text}"})

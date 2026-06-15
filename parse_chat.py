import json
from bs4 import BeautifulSoup
import re

def extract_chatgpt_shared_link(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()
    soup = BeautifulSoup(html, 'html.parser')
    
    # Try finding __NEXT_DATA__
    script = soup.find('script', id='__NEXT_DATA__')
    if script:
        try:
            data = json.loads(script.string)
            print("Found __NEXT_DATA__")
            # Usually the conversation is in props.pageProps.serverResponse.data...
            # I will just dump the text
            return
        except Exception as e:
            pass

    # New ChatGPT links use a different format. Let's look for script tags that might contain the conversation.
    for tag in soup.find_all('script'):
        if tag.string and ('"message"' in tag.string or '{"mapping"' in tag.string):
            print("Found potential conversation data in a script tag.")
            # Search for text content
            texts = re.findall(r'"parts":\["([^"]+)"\]', tag.string)
            if texts:
                for t in texts:
                    print(t.replace('\\n', '\n'))
                    print('-'*40)
            else:
                print("Could not parse parts. Dumping raw string snippet:")
                print(tag.string[:1000])

if __name__ == "__main__":
    filepath = r"C:\Users\Admin\.gemini\antigravity\brain\1b8292d7-263c-41dd-ac34-a1be8e08158d\.system_generated\steps\256\content.md"
    extract_chatgpt_shared_link(filepath)

#!/Users/flopez2/.pyenv/shims/python3

import requests # type: ignore
import os

USER = os.getenv("UPDATE_JIRA_PIRG_API_EMAIL") 
TOKEN = os.getenv("UPDATE_JIRA_PIRG_API_TOKEN") 
output_dir = "confluence_pages"

base_url = "https://hpcrcf.atlassian.net/wiki"
auth = (USER, TOKEN)


def get_page_content(page_id, title, ancestors):
    url = f"{base_url}/rest/api/content/{page_id}"
    params = {"expand": "body.export_view,ancestors"}
    r = requests.get(url, auth=auth, params=params)
    data = r.json()
    
    html_body = data["body"]["export_view"]["value"]
    
    folder_path = os.path.join(output_dir, *[a["title"] for a in ancestors])
    os.makedirs(folder_path, exist_ok=True)
    
    safe_title = "".join(c if c.isalnum() or c in " -_" else "_" for c in title)
    filepath = os.path.join(folder_path, f"{safe_title}.html")
    
    full_html = f"""<!DOCTYPE html>
    <html>
    <head><meta charset="utf-8"><title>{title}</title></head>
    <body>
    <h1>{title}</h1>
    {html_body}
    </body>
    </html>"""
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(full_html)
    
    print(f"Saved: {filepath}")

def get_children(page_id):
    url = f"{base_url}/rest/api/content/{page_id}/child/page"
    params = {"limit": 100, "start": 0}
    children = []
    while True:
        r = requests.get(url, auth=auth, params=params)
        data = r.json()
        children.extend(data["results"])
        if len(data["results"]) < 100:
            break
        params["start"] += 100
    return children

def crawl_and_download(page_id, ancestors=[]):
    children = get_children(page_id)
    for page in children:
        current_ancestors = ancestors + [{"title": page["title"]}]
        get_page_content(page["id"], page["title"], ancestors)
        crawl_and_download(page["id"], current_ancestors)  # recurse

def main():
    url = f"{base_url}/rest/api/content"
    params = {"spaceKey": "TW", "limit": 100, "start": 0, "type": "page", "depth": "root"}
    r = requests.get(url, auth=auth, params=params)
    for page in r.json()["results"]:
        get_page_content(page["id"], page["title"], [])
        crawl_and_download(page["id"], [{"title": page["title"]}])

if __name__ == "__main__":
    main()

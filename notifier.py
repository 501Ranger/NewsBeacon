import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
import google.generativeai as genai
import config
from typing import List, Dict

def send_xxtui_message(title: str, content: str) -> bool:
    """
    Sends a message via the xxtui API.
    API Docs: https://xxtui.com/
    """
    if not config.XXTUI_TOKEN:
        print("WARNING: XXTUI_TOKEN is not set properly! Skip sending.")
        return False
        
    url = f"https://www.xxtui.com/xxtui/{config.XXTUI_TOKEN}"
    
    # According to xxtui API: content is required, title is optional. 
    # Max length for content is 2500 chars. We truncate if necessary.
    if len(content) > 2500:
        content = content[:2490] + "...(截断)"
        
    payload = {
        "title": title[:20],  # Title max 20 chars
        "content": content
    }
    
    try:
        # Configure retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session = requests.Session()
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        
        # recommend POST, application/json
        response = session.post(url, json=payload, timeout=15)
        response.raise_for_status()
        result = response.json()
        if result.get("code") == 0:
            print(f"Successfully sent layout: {title}")
            return True
        else:
            print(f"Failed to send to xxtui: {result}")
            return False
    except Exception as e:
        print(f"Error sending to xxtui: {e}")
        return False

def push_news(news_items: List[Dict]):
    """
    Format and push a list of news items.
    If the list is empty, nothing is pushed.
    """
    if not news_items:
        print("No new news to push.")
        return
        
    grouped = {}
    for item in news_items:
        feed = item['feed_name']
        if feed not in grouped:
            grouped[feed] = []
        grouped[feed].append(item)
        
    content_lines = []
    content_lines.append("为您奉上最新新闻简讯：\n")
    
    count = 1
    for feed_name, items in grouped.items():
        content_lines.append(f"【{feed_name}】")
        for item in items:
            title = item['title']
            link = item.get('link', '')
            content_lines.append(f"{count}. {title}")
            if link:
                content_lines.append(f"链接: {link}")
            count += 1
        content_lines.append("")
        
    content = "\n".join(content_lines)
    
    # Summarize with Gemini
    if config.GEMINI_API_KEY and config.GEMINI_API_KEY != "YOUR_GEMINI_API_KEY_HERE":
        try:
            print("Summarizing news with Gemini...")
            genai.configure(api_key=config.GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-2.5-flash")
            
            prompt = (
                "我已经获取了以下最新的国际新闻RSS推送。"
                "请帮我将这些新闻整理成一段精简、易于阅读的中文新闻简报（字数控制在800字以内，重点突出当天的重大进展）。"
                "如果有重复或相似的新闻，请合并。\n"
                "【强调】：直接输出简报正文，不要有任何寒暄、开场白或者结语（必须去掉类似“好的，作为一名资深...”之类的废话，同时再每个新闻开头加入序号和加粗小标题）。\n\n"
                "新闻列表：\n" + content
            )
            response = model.generate_content(prompt)
            final_content = response.text.strip()
            print("Gemini summarization successful.")
        except Exception as e:
            print(f"Error during Gemini summarization: {e}. Falling back to raw content.")
            final_content = content
    else:
        print("GEMINI_API_KEY not set. Using raw content.")
        final_content = content
        
    send_xxtui_message(title="每日新闻简讯推送", content=final_content)

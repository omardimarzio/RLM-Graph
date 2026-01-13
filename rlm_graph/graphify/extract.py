import re
from typing import List, Dict, Any

def extract_entities(text: str) -> List[Dict[str, Any]]:
    """
    Extracts entities from text using simple heuristics.
    Returns list of {'name': str, 'type': str, ...}
    """
    entities = []
    seen = set()

    # 1. Backticked code (variables, function names)
    code_matches = re.findall(r'`([^`\n]+)`', text)
    for m in code_matches:
        if len(m) < 2 or len(m) > 50: continue # Filter noise
        if m in seen: continue
        
        entities.append({'name': m, 'type': 'Code'})
        seen.add(m)

    # 2. Markdown Links [text](url) -> Entity(text) with url prop?
    # Or maybe treat as CITES edge?
    # For now, extract as Entity of type 'Reference'
    link_matches = re.findall(r'\[([^\]]+)\]\(([^\)]+)\)', text)
    for txt, url in link_matches:
        name = txt.strip()
        if not name or name in seen: continue
        
        entities.append({'name': name, 'type': 'Reference', 'url': url})
        seen.add(name)

    # 3. Capitalized Terms (Heuristic: "The [CamelCase]")
    # Very noisy, maybe skip for MVP unless user specifically asked.
    # PRD says "Entity extraction simple".
    
    return entities

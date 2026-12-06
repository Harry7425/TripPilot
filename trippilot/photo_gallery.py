"""Small Wikimedia Commons photo galleries embedded in the Streamlit interface."""

import html
import json

import streamlit as st


def render_photo_gallery(cards, *, columns=3, height=None, gallery_id="gallery"):
    """Render relevant Commons photos with attribution and graceful image fallbacks.

    Each card needs query, region, title, description, and optional metadata rows.
    The browser queries Commons directly, so no API key or paid image service is needed.
    """
    if not cards:
        return
    columns = max(1, min(int(columns), 4))
    safe_id = "g" + "".join(ch for ch in str(gallery_id) if ch.isalnum())[:32]
    blocks = []
    for index, card in enumerate(cards):
        is_hero = bool(card.get("hero"))
        is_itinerary = bool(card.get("itinerary"))
        meta = "".join(
            f'<span class="meta-pill">{html.escape(str(value))}</span>'
            for value in card.get("meta", []) if value
        )
        hero_content = ""
        if is_hero:
            hero_content = f'<div class="hero-message"><span>{html.escape(str(card.get("eyebrow", "TRIPPILOT · SMART TRAVEL PLANNING")))}</span><h1>{html.escape(str(card["title"]))}</h1><p>{html.escape(str(card.get("description", "")))}</p></div>'
        score = card.get("score")
        score_html = f'<span class="card-score">{html.escape(str(score))}</span>' if score is not None else ""
        if is_itinerary:
            marker = int(card.get("order", index + 1))
            blocks.append(f"""
        <article class="itinerary-card" data-query="{html.escape(str(card['query']), quote=True)}" data-region="{html.escape(str(card['region']), quote=True)}">
          <div class="photo-frame">
            <div class="photo-placeholder"><span class="placeholder-mark">✦</span><span>Finding a photo of {html.escape(str(card['title']))}</span></div>
            <img class="destination-photo" alt="{html.escape(str(card['title']), quote=True)} in {html.escape(str(card['region']), quote=True)}">
          </div>
          <div class="itinerary-copy">
            <h3>{html.escape(str(card['title']))}</h3>
            <p>{html.escape(str(card.get('description', '')))}</p>
            <div class="meta-row">{meta}</div>
            <a class="photo-credit" target="_blank" rel="noopener noreferrer" hidden></a>
          </div>
          <span class="stop-marker">{marker}</span>
        </article>
        """)
        else:
            blocks.append(f"""
        <article class="photo-card{' hero-card' if is_hero else ''}">
          <div class="photo-frame" data-query="{html.escape(str(card['query']), quote=True)}" data-region="{html.escape(str(card['region']), quote=True)}">
            <div class="photo-placeholder"><span class="placeholder-mark">✦</span><span>Finding a photo of {html.escape(str(card['title']))}</span></div>
            <img class="destination-photo" alt="{html.escape(str(card['title']), quote=True)} in {html.escape(str(card['region']), quote=True)}">
            <div class="photo-overlay"><span>{html.escape(str(card.get('eyebrow', card['region'])))}</span></div>{hero_content}
          </div>
          <div class="photo-copy{' hero-copy' if is_hero else ''}">
            <div class="photo-heading"><h3>{html.escape(str(card['title']))}{score_html}</h3><span class="position">{index + 1:02d}</span></div>
            <p>{html.escape(str(card.get('description', '')))}</p>
            <div class="meta-row">{meta}</div>
            <a class="photo-credit" target="_blank" rel="noopener noreferrer" hidden></a>
          </div>
        </article>
        """)

    is_itinerary_gallery = bool(cards and cards[0].get("itinerary"))
    content_height = height or (
        len(cards) * 320 + 40 if is_itinerary_gallery
        else 440
    )
    card_data = [{"query": c["query"], "region": c["region"]} for c in cards]
    json_data = json.dumps(card_data, ensure_ascii=False).replace("</", "<\\/")
    doc = f"""    <!doctype html><html><head><meta charset="utf-8"><style>
      @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;600&family=JetBrains+Mono:wght@400;500&display=swap');
      *{{box-sizing:border-box}} :root{{--bg:#0A0B0D;--surface:#14161A;--surface2:#1B1E24;--line:#2A2E36;--silver:#9AA3B2;--silver-light:#C3CAD6;--silver-chip:#B4BBC8;--text:#F2F4F7;--crimson:#E0243F;--crimson-hover:#F0344F;--crimson-dim:#8E1A2B}}
      body{{margin:0;padding:3px;background:transparent;color:var(--text);font-family:Inter,"Segoe UI",system-ui,sans-serif;font-size:14px;line-height:1.5;overflow:hidden}}
      .gallery{{display:flex;align-items:stretch;gap:16px;height:420px;padding-bottom:10px;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:thin;scrollbar-color:#8E1A2B #2A2E36;overscroll-behavior-x:contain}}
      .gallery::-webkit-scrollbar{{height:8px}}.gallery::-webkit-scrollbar-track{{background:#2A2E36;border-radius:99px}}.gallery::-webkit-scrollbar-thumb{{background:#8E1A2B;border-radius:99px}}
      .photo-card{{display:flex;flex:0 0 min({100 / columns:.3f}%,360px);flex-direction:column;height:410px;min-width:0;overflow:hidden;border:1px solid var(--line);border-radius:16px;background:var(--surface);scroll-snap-align:start;transition:border-color .2s ease}}
      .hero-card{{flex-basis:100%;height:410px}}
      .photo-card:hover{{border-color:var(--crimson-dim)}}
      .photo-frame{{height:205px;flex:0 0 205px;position:relative;overflow:hidden;background:linear-gradient(135deg,#2A2E36,#1B1E24)}}
      .hero-card{{border-radius:22px}}.hero-card .photo-frame{{height:390px;flex-basis:390px}}
      .hero-card .photo-frame:after{{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(90deg,rgba(10,11,13,.9) 0%,rgba(10,11,13,.58) 48%,rgba(10,11,13,.07) 100%),linear-gradient(0deg,rgba(10,11,13,.55),transparent 48%)}}
      .hero-card .destination-photo{{filter:brightness(.88)}}.hero-copy{{display:none}}
      .hero-message{{position:absolute;z-index:3;left:clamp(20px,5vw,56px);bottom:clamp(20px,5vw,50px);max-width:min(920px,82%);color:#fff;text-shadow:0 2px 18px rgba(0,0,0,.65)}}
      .hero-message span{{display:inline-block;padding:7px 11px;border-radius:99px;background:rgba(10,11,13,.72);border:1px solid var(--line);font:500 11px/1.4 "JetBrains Mono",monospace;letter-spacing:.08em;color:var(--silver-light);backdrop-filter:blur(8px)}}
      .hero-message h1{{font-family:"Space Grotesk",Inter,sans-serif;font-size:clamp(30px,5vw,64px);letter-spacing:-.015em;line-height:1.04;margin:15px 0 10px;color:white}}
      .hero-message p{{font-size:16px;line-height:1.5;margin:0;color:var(--silver-light);max-width:590px;text-shadow:0 1px 8px rgba(0,0,0,.7)}}
      .destination-photo{{display:block;position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .25s ease,transform .45s ease}}
      .photo-card:hover .destination-photo{{transform:scale(1.035)}}
      .photo-placeholder{{position:absolute;z-index:2;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;color:var(--silver-light);font-size:12px;text-align:center;padding:18px}}
      .placeholder-mark{{font-size:25px;color:var(--crimson)}}
      .photo-overlay{{position:absolute;z-index:2;left:12px;bottom:12px;display:none;padding:5px 9px;border-radius:99px;background:rgba(10,11,13,.82);color:var(--text);font:500 11px/1.4 "JetBrains Mono",monospace;letter-spacing:.08em;text-transform:uppercase}}
      .photo-copy{{display:flex;min-height:0;flex:1;flex-direction:column;padding:12px}}
      .photo-heading{{display:flex;align-items:flex-start;justify-content:space-between;gap:10px}}
      h3{{font-family:"Space Grotesk",Inter,sans-serif;font-size:15px;letter-spacing:-.015em;line-height:1.25;margin:0;color:var(--text);font-weight:600}}
      .card-score{{display:inline-block;margin-left:8px;color:var(--crimson);font:500 11px/1.3 "JetBrains Mono",monospace;white-space:nowrap}}
      .position{{font:500 11px/1.4 "JetBrains Mono",monospace;color:var(--crimson);letter-spacing:.1em}}
      p{{font-size:13px;line-height:1.5;margin:8px 0 11px;color:var(--silver);min-height:0;max-height:4.5em;overflow:auto}}
      .meta-row{{display:flex;flex-wrap:wrap;gap:6px}}
      .meta-pill{{font:400 11px/1.4 "JetBrains Mono",monospace;padding:4px 8px;background:var(--surface2);border:1px solid var(--line);color:var(--silver-chip);border-radius:99px}}
      .photo-credit{{display:block;max-height:2.8em;overflow:auto;overflow-wrap:anywhere;margin-top:8px;color:var(--silver);font:400 10px/1.4 "JetBrains Mono",monospace;text-decoration:none;scrollbar-width:thin}}
      .photo-credit:hover{{text-decoration:underline;color:var(--crimson-hover)}}
      .itinerary-gallery{{position:relative;display:grid;gap:12px;margin-left:14px;padding-left:30px}}
      .itinerary-gallery:before{{content:"";position:absolute;left:14px;top:14px;bottom:14px;border-left:2px dashed #8E1A2B}}
      .itinerary-card{{position:relative;display:flex;align-items:center;gap:12px;min-width:0;padding:12px;border:1px solid var(--line);border-radius:16px;background:var(--surface)}}
      .itinerary-card .photo-frame{{flex:0 0 116px;width:116px;height:92px;border-radius:10px}}
      .itinerary-card .destination-photo{{border-radius:10px}}
      .itinerary-copy{{min-width:0;flex:1}}.itinerary-copy h3{{font-size:16px}}.itinerary-copy p{{margin:5px 0 8px;min-height:0}}
      .stop-marker{{position:absolute;left:-46px;top:50%;transform:translateY(-50%);display:grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--crimson);box-shadow:0 0 0 5px #0A0B0D;color:#fff;font:500 12px "JetBrains Mono",monospace}}
      @media(prefers-reduced-motion:reduce){{.photo-card,.destination-photo{{transition:none}}}}
      @media(max-width:760px){{.gallery{{height:390px;gap:12px}}.photo-card{{flex-basis:44%;height:380px}}.photo-frame{{height:170px;flex-basis:170px}}.hero-card{{flex-basis:100%;height:340px}}.hero-card .photo-frame{{height:340px;flex-basis:340px}}.itinerary-gallery{{margin-left:10px;padding-left:24px}}.itinerary-gallery:before{{left:11px}}.itinerary-card{{align-items:flex-start;gap:8px;padding:10px}}.itinerary-card .photo-frame{{flex-basis:80px;width:80px;height:80px}}.stop-marker{{left:-38px;width:26px;height:26px}}}}
      @media(max-width:480px){{.photo-card{{flex-basis:82%;height:380px}}.photo-frame{{height:180px;flex-basis:180px}}.hero-card{{flex-basis:100%;height:340px}}.hero-card .photo-frame{{height:340px;flex-basis:340px}}.itinerary-gallery{{margin-left:8px;padding-left:22px}}.itinerary-gallery:before{{left:10px}}.itinerary-card .photo-frame{{flex-basis:72px;width:72px;height:72px}}.stop-marker{{left:-35px;width:24px;height:24px}}.itinerary-copy h3{{font-size:14px}}.itinerary-copy p{{font-size:12px}}.itinerary-copy .photo-credit{{font-size:9px}}.itinerary-card .meta-row{{gap:4px}}.itinerary-card .meta-pill{{font-size:10px;padding:3px 6px}}}}
    </style></head><body>
    <div class="{'itinerary-gallery' if is_itinerary_gallery else 'gallery'}" id="{safe_id}">{''.join(blocks)}</div>
    <script>
    const entries={json_data};
    const root=document.getElementById("{safe_id}");
    const clean=s=>{{const el=document.createElement('span');el.innerHTML=s||'';return el.textContent||el.innerText||'';}};
    const meaningful=s=>(s||'').toLowerCase().normalize('NFKD').replace(/[^a-z0-9 ]/g,' ').split(/\\s+/).filter(x=>x.length>2&&!['the','and','for','india','photo','view','near','from','with'].includes(x));
    async function commons(query,region){{
      const cacheKey='trippilot.commons.v3.'+query+'|'+region;
      try{{const cached=sessionStorage.getItem(cacheKey);if(cached)return JSON.parse(cached);}}catch(e){{}}
      const params=new URLSearchParams({{action:'query',generator:'search',gsrsearch:`${{query}} ${{region}} India`,gsrnamespace:'6',gsrlimit:'8',prop:'imageinfo',iiprop:'url|extmetadata',iiurlwidth:'1000',format:'json',origin:'*'}});
      const response=await fetch('https://commons.wikimedia.org/w/api.php?'+params.toString(),{{headers:{{'Accept':'application/json'}}}});
      if(!response.ok)throw new Error('Commons search failed');
      const data=await response.json();
      const tokens=meaningful(query);
      const pages=Object.values((data.query&&data.query.pages)||{{}}).sort((a,b)=>(a.index||99)-(b.index||99));
      const candidates=pages.map(page=>{{const info=(page.imageinfo||[])[0]||{{}};const meta=info.extmetadata||{{}};const words=meaningful(page.title+' '+clean((meta.ImageDescription||{{}}).value));const matched=tokens.filter(token=>words.some(word=>word===token||word.includes(token)||token.includes(word)));return {{page,info,meta,score:matched.length}};}})
        .filter(item=>item.info.thumburl&&item.score>=Math.min(2,tokens.length)&&!item.page.title.toLowerCase().endsWith('.pdf')).sort((a,b)=>b.score-a.score).slice(0,5)
        .map(item=>({{src:item.info.thumburl.split('?')[0],source:item.info.descriptionurl||item.info.url,author:clean((item.meta.Artist||{{}}).value)||'Wikimedia Commons contributor',license:clean((item.meta.LicenseShortName||{{}}).value)||'See source license'}}));
      try{{sessionStorage.setItem(cacheKey,JSON.stringify(candidates));}}catch(e){{}}
      return candidates;
    }}
    root.querySelectorAll('.photo-card,.itinerary-card').forEach(async(card,index)=>{{
      const frame=card.querySelector('.photo-frame'),img=card.querySelector('img'),placeholder=card.querySelector('.photo-placeholder'),overlay=card.querySelector('.photo-overlay'),credit=card.querySelector('.photo-credit');
      const entry=entries[index];
      try{{
        const candidates=await commons(entry.query,entry.region);
        if(!candidates.length)throw new Error('No destination-matched photo found');
        let cursor=0;
        const tryNext=()=>{{if(cursor>=candidates.length){{img.style.display='none';placeholder.innerHTML='<span class="placeholder-mark">✦</span><span>Photo temporarily unavailable</span>';placeholder.style.display='flex';return;}}const item=candidates[cursor++];img.onload=()=>{{placeholder.style.display='none';img.style.opacity='1';if(overlay){{overlay.style.display='block';overlay.textContent=entry.region;}}credit.href=item.source;credit.textContent=`Photo: ${{item.author}} · ${{item.license}} · Wikimedia Commons`;credit.hidden=false;}};img.onerror=tryNext;img.src=item.src;}};
        tryNext();
      }}catch(error){{placeholder.innerHTML='<span class="placeholder-mark">✦</span><span>Destination photo will appear when Wikimedia Commons is reachable.</span>';}}
    }});
    </script></body></html>"""
    st.iframe(doc, height=content_height)


def destination_cards(region, place_rows, featured_names=None):
    """Create visual card data from selected-region attraction records."""
    image_queries = {
        "Coffee Plantation Visit": "Coffee plantation estate Coorg Kodagu",
        "Raja's Seat": "Raja's Seat Madikeri Coorg",
        "Hadimba Devi Temple": "Hidimba Devi Temple Manali",
        "Mysore Palace": "Mysore Palace Mysuru Karnataka",
        "Bangalore Palace": "Bangalore Palace Bengaluru",
    }
    selected = place_rows[place_rows.region == region]
    if featured_names:
        ordered = [name for name in featured_names if name in set(selected.name)]
        selected = selected.set_index("name").loc[ordered].reset_index() if ordered else selected
    result = []
    for row in selected.itertuples(index=False):
        result.append({
            "query": image_queries.get(row.name, row.name),
            "region": region,
            "title": row.name,
            "description": row.description,
            "meta": [
                f"{row.visit_hours:g} hrs",
                f"₹{row.activity_cost:g} entry · sample estimate",
                row.category,
            ],
        })
    return result

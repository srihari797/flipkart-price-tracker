from fastapi import FastAPI, Query, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import os

import database as db
import scraper
import emailer

app = FastAPI(title="Flipkart Price Tracker & Product Intelligence UI", version="1.3.2")

# Initialize database
try:
    db.init_db()
except Exception as e:
    print(f"Warning: db.init_db() error: {e}")

# Safely mount static files if directory exists
static_dir = os.path.join(os.path.dirname(__file__), "static")
try:
    if os.path.exists(static_dir):
        app.mount("/static", StaticFiles(directory=static_dir), name="static")
except Exception:
    pass

@app.middleware("http")
async def vercel_routing_middleware(request: Request, call_next):
    """Handle Vercel serverless rewrite paths seamlessly"""
    fwd_path = request.headers.get("x-matched-path") or request.headers.get("x-forwarded-uri") or request.headers.get("x-vercel-rewrite-path")
    if fwd_path:
        clean_path = fwd_path.split("?")[0]
        if request.scope["path"] in ["/api/index.py", "/api/index", "/api/index/"] and clean_path:
            request.scope["path"] = clean_path
    return await call_next(request)

class TrackProductRequest(BaseModel):
    title: str
    link: str
    img_url: Optional[str] = None
    current_price: int
    mrp: Optional[int] = None
    rating: Optional[float] = 4.2
    discount: Optional[int] = 0
    target_price: Optional[int] = None
    user_email: Optional[str] = None

class TargetPriceRequest(BaseModel):
    product_id: int
    target_price: int
    user_email: Optional[str] = None

class TestEmailRequest(BaseModel):
    email: str
    product_id: Optional[int] = None
    product_title: Optional[str] = None
    image_url: Optional[str] = None
    old_price: Optional[int] = None
    new_price: Optional[int] = None
    target_price: Optional[int] = None
    product_url: Optional[str] = None

def load_template(filename: str):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, "templates", filename),
        os.path.join(base_dir, "api", "templates", filename),
        os.path.join(os.getcwd(), "templates", filename),
        os.path.join(os.getcwd(), "api", "templates", filename),
        f"/var/task/templates/{filename}",
        f"/var/task/api/templates/{filename}",
    ]
    for p in candidates:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                return f.read()
    return None

def load_index_html():
    return load_template("index.html") or "<h1>Flipkart Scraper & Price Tracker UI</h1>"

@app.get("/", response_class=HTMLResponse)
@app.get("/api/index.py", response_class=HTMLResponse)
@app.get("/api/index", response_class=HTMLResponse)
@app.get("/api", response_class=HTMLResponse)
@app.get("/api/", response_class=HTMLResponse)
def get_dashboard():
    return HTMLResponse(content=load_index_html())

@app.get("/how-it-works", response_class=HTMLResponse)
def get_how_it_works():
    html = load_template("how-it-works.html")
    if not html:
        raise HTTPException(status_code=404, detail="Page not found")
    return HTMLResponse(content=html)

@app.get("/faq", response_class=HTMLResponse)
def get_faq():
    html = load_template("faq.html")
    if not html:
        raise HTTPException(status_code=404, detail="Page not found")
    return HTMLResponse(content=html)

@app.get("/about", response_class=HTMLResponse)
def get_about():
    html = load_template("about.html")
    if not html:
        raise HTTPException(status_code=404, detail="Page not found")
    return HTMLResponse(content=html)

@app.get("/contact", response_class=HTMLResponse)
def get_contact():
    html = load_template("contact.html")
    if not html:
        raise HTTPException(status_code=404, detail="Page not found")
    return HTMLResponse(content=html)

@app.get("/privacy-policy", response_class=HTMLResponse)
def get_privacy_policy():
    html = load_template("privacy-policy.html")
    if not html:
        raise HTTPException(status_code=404, detail="Page not found")
    return HTMLResponse(content=html)

@app.get("/terms", response_class=HTMLResponse)
def get_terms():
    html = load_template("terms.html")
    if not html:
        raise HTTPException(status_code=404, detail="Page not found")
    return HTMLResponse(content=html)

@app.get("/guides", response_class=HTMLResponse)
def get_guides():
    html = load_template("guides.html")
    if not html:
        raise HTTPException(status_code=404, detail="Page not found")
    return HTMLResponse(content=html)

@app.get("/guides/how-to-track-flipkart-product-prices", response_class=HTMLResponse)
def get_guide_track_prices():
    html = load_template("guide-track-prices.html")
    if not html:
        raise HTTPException(status_code=404, detail="Page not found")
    return HTMLResponse(content=html)

@app.get("/guides/how-price-history-and-sale-drops-work", response_class=HTMLResponse)
def get_guide_price_history():
    html = load_template("guide-price-history.html")
    if not html:
        raise HTTPException(status_code=404, detail="Page not found")
    return HTMLResponse(content=html)

@app.get("/googlee69d03e589fa77c4.html", response_class=HTMLResponse)
def google_site_verification():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, "public", "googlee69d03e589fa77c4.html"),
        os.path.join(os.getcwd(), "public", "googlee69d03e589fa77c4.html"),
        "/var/task/public/googlee69d03e589fa77c4.html",
    ]
    for p in candidates:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                return HTMLResponse(content=f.read(), media_type="text/html")
    # Vercel's @vercel/python runtime strips public/ from /var/task
    return HTMLResponse(
        content="google-site-verification: googlee69d03e589fa77c4.html",
        media_type="text/html",
    )

@app.get("/sitemap.xml")
def sitemap_xml():
    base = "https://flipkart-price-tracker-dun.vercel.app"
    lastmod = "2027-01-01"
    paths = [
        "/",
        "/how-it-works",
        "/faq",
        "/about",
        "/contact",
        "/privacy-policy",
        "/terms",
        "/guides",
        "/guides/how-to-track-flipkart-product-prices",
        "/guides/how-price-history-and-sale-drops-work",
    ]
    urls_xml = "\n".join(
        f"  <url>\n    <loc>{base}{p}</loc>\n    <lastmod>{lastmod}</lastmod>\n  </url>"
        for p in paths
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls_xml}\n"
        "</urlset>\n"
    )
    return Response(content=xml, media_type="application/xml")

@app.get("/robots.txt")
def robots_txt():
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Sitemap: https://flipkart-price-tracker-dun.vercel.app/sitemap.xml\n"
    )
    return Response(content=body, media_type="text/plain")

@app.get("/og-image.png")
def og_image():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, "static", "og-image.png"),
        os.path.join(os.getcwd(), "static", "og-image.png"),
        "/var/task/static/og-image.png",
    ]
    for p in candidates:
        if os.path.exists(p):
            with open(p, "rb") as f:
                return Response(
                    content=f.read(),
                    media_type="image/png",
                    headers={"Cache-Control": "public, max-age=86400"},
                )
    raise HTTPException(status_code=404, detail="OG image not found")

@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "Flipkart Price Tracker"}

@app.get("/api/search")
def search_products(q: str = Query(..., min_length=1, description="Product search query")):
    try:
        results = scraper.search_flipkart(q)
        return {"success": True, "count": len(results), "query": q, "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/tracked")
def get_tracked():
    products = db.get_all_tracked_products()
    return {"success": True, "count": len(products), "products": products}

@app.get("/api/tracked/{product_id}")
def get_tracked_item(product_id: int):
    p = db.get_product_details(product_id)
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"success": True, "product": p}

@app.post("/api/track")
def track_product(req: TrackProductRequest):
    mrp = req.mrp if req.mrp else int(req.current_price * 1.15)
    product_id = db.add_tracked_product(
        title=req.title,
        product_url=req.link,
        image_url=req.img_url,
        current_price=req.current_price,
        mrp=mrp,
        rating=req.rating,
        discount=req.discount,
        target_price=req.target_price,
        user_email=req.user_email
    )
    return {"success": True, "message": "Product tracked successfully", "product_id": product_id}

@app.delete("/api/track/{product_id}")
def untrack_product(product_id: int):
    db.delete_tracked_product(product_id)
    return {"success": True, "message": "Product removed from tracking"}

@app.post("/api/set-target-price")
def set_target_price(req: TargetPriceRequest):
    db.update_target_price(req.product_id, req.target_price, req.user_email)
    return {"success": True, "message": "Target price and alert email updated"}

@app.post("/api/test-email")
def test_email(req: TestEmailRequest):
    title = req.product_title
    image_url = req.image_url
    old_price = req.old_price
    new_price = req.new_price
    target_price = req.target_price
    product_url = req.product_url

    # If product_id given, lookup exact details from DB
    if req.product_id:
        p = db.get_product_details(req.product_id)
        if p:
            title = p.get("title") or title
            image_url = p.get("image_url") or image_url
            new_price = p.get("current_price") or new_price
            old_price = p.get("mrp") or int((new_price or 49999) * 1.15)
            target_price = p.get("target_price") or int((new_price or 49999) * 0.95)
            product_url = p.get("product_url") or product_url

    # Sensible fallbacks if any field is still missing
    title = title or "Flipkart Tracked Product"
    new_price = new_price or 49999
    old_price = old_price or int(new_price * 1.15)
    target_price = target_price or int(new_price * 0.95)
    product_url = product_url or "https://www.flipkart.com"
    if not image_url:
        image_url = "https://rukminim2.flixcart.com/image/312/312/xif0q/mobile/n/c/d/-resized-original-imahfvuab7e6shug.jpeg?q=70"

    success, msg = emailer.send_price_drop_email(
        recipient_email=req.email,
        product_title=title,
        old_price=old_price,
        new_price=new_price,
        target_price=target_price,
        product_url=product_url,
        image_url=image_url
    )
    return {"success": success, "message": msg}

@app.post("/api/refresh/{product_id}")
def refresh_product_price(product_id: int):
    product = db.get_product_details(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    old_price = product["current_price"]
    new_price = scraper.fetch_live_price(product["title"], product["product_url"])
    if not new_price:
        new_price = old_price

    db.update_product_price(product_id, new_price)
    updated = db.get_product_details(product_id)

    # Email Alert check condition
    email_sent = False
    email_msg = None
    target_price = updated.get("target_price") or int(old_price * 0.95)
    user_email = updated.get("user_email")

    if user_email and (new_price <= target_price or new_price < old_price):
        email_sent, email_msg = emailer.send_price_drop_email(
            recipient_email=user_email,
            product_title=updated["title"],
            old_price=old_price,
            new_price=new_price,
            target_price=target_price,
            product_url=updated["product_url"],
            image_url=updated["image_url"]
        )

    return {
        "success": True, 
        "message": f"Updated price to ₹{new_price:,}" + (f" | 📧 {email_msg}" if email_sent else ""),
        "product": updated
    }

@app.post("/api/refresh-all")
def refresh_all_products():
    products = db.get_all_tracked_products()
    updated_count = 0
    email_alerts_sent = 0

    for p in products:
        old_price = p["current_price"]
        new_price = scraper.fetch_live_price(p["title"], p["product_url"])
        if new_price:
            db.update_product_price(p["id"], new_price)
            updated_count += 1
            
            target_price = p.get("target_price") or int(old_price * 0.95)
            user_email = p.get("user_email")
            if user_email and (new_price <= target_price or new_price < old_price):
                sent, _ = emailer.send_price_drop_email(
                    recipient_email=user_email,
                    product_title=p["title"],
                    old_price=old_price,
                    new_price=new_price,
                    target_price=target_price,
                    product_url=p["product_url"],
                    image_url=p["image_url"]
                )
                if sent:
                    email_alerts_sent += 1

    return {"success": True, "message": f"Refreshed {updated_count} products ({email_alerts_sent} email alerts sent)"}

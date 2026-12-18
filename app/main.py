from pathlib import Path
from urllib.parse import unquote

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import db
from app.engine import agent

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="PetLedger")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


def format_naira(value):
    try:
        amount = float(value)
    except (TypeError, ValueError):
        amount = 0.0
    return f"₦{amount:,.2f}"


templates.env.filters["naira"] = format_naira


def current_user(request):
    return unquote(request.cookies.get("petledger_user") or "").strip()[:40]


def render(request, name, context=None, status_code=200):
    data = {"request": request, "user": current_user(request), "active": ""}
    if context:
        data.update(context)
    return templates.TemplateResponse(
        request=request,
        name=name,
        context=data,
        status_code=status_code,
    )


async def read_json(request):
    try:
        body = await request.json()
        return body if isinstance(body, dict) else {}
    except Exception:
        return {}


@app.get("/", response_class=HTMLResponse)
def shop(request: Request):
    return render(request, "shop.html", {"active": "shop", "products": db.list_products()})


@app.get("/gate", response_class=HTMLResponse)
def gate(request: Request):
    return render(request, "gate.html", {"active": "gate"})


@app.get("/product/{product_id}", response_class=HTMLResponse)
def product(request: Request, product_id: int):
    item = db.get_product(product_id)
    if not item:
        return render(request, "not_found.html", {"active": "shop"}, status_code=404)
    return render(request, "product.html", {"active": "shop", "product": item})


@app.get("/cart", response_class=HTMLResponse)
def cart(request: Request):
    return render(request, "cart.html", {"active": "cart"})


@app.get("/orders", response_class=HTMLResponse)
def orders(request: Request):
    username = current_user(request)
    placed = request.query_params.get("placed") == "1"
    return render(request, "orders.html", {
        "active": "orders",
        "orders": db.list_orders(username),
        "placed": placed,
    })


@app.get("/account", response_class=HTMLResponse)
def account(request: Request):
    return render(request, "account.html", {"active": "account"})


@app.get("/owner", response_class=HTMLResponse)
def owner(request: Request):
    return render(request, "owner.html", {"active": "owner"})


@app.get("/api/products")
def api_products():
    return JSONResponse({"products": db.list_products()})


@app.post("/api/checkout")
async def api_checkout(request: Request):
    body = await read_json(request)
    result = db.place_order(body.get("username"), body.get("items"))
    return JSONResponse(result, status_code=200 if result.get("ok") else 400)


@app.post("/api/owner/chat")
async def api_owner_chat(request: Request):
    body = await read_json(request)
    question = str(body.get("question") or "").strip()
    if not question:
        return JSONResponse({"ok": False, "answer": "Please type a question.", "notice": ""})
    if len(question) > 500:
        return JSONResponse({"ok": False, "answer": "Please keep your question under 500 characters.", "notice": ""})
    try:
        result = agent.ask(question)
    except Exception:
        result = {"ok": False, "answer": "Assistant is offline", "notice": ""}
    return JSONResponse(result)


@app.post("/api/owner/reset")
def api_owner_reset():
    try:
        db.clear_purchases()
        return JSONResponse({"ok": True, "message": "Purchases cleared."})
    except Exception:
        return JSONResponse(
            {"ok": False, "error": "Could not clear purchases. Please try again."},
            status_code=500,
        )

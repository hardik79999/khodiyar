from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import time
from contextlib import asynccontextmanager
from app.db.database import engine
from app.api.v1.routers import auth, users, products, orders, admin
from fastapi.staticfiles import StaticFiles
from app.api.v1.routers import auth, users, products, orders, admin, cart 
from app.api.v1.routers import auth, users, products, orders, admin, cart, chat # 'chat' add kiya

@asynccontextmanager
async def lifespan(app: FastAPI):
    # App startup
    yield
    # App shutdown: Gracefully close DB connections
    await engine.dispose()

app = FastAPI(
    title="Multi-Vendor E-Commerce API",
    description="Backend API for Ecommerce using FastAPI and MySQL",
    version="1.0.0",
    lifespan=lifespan
)

# --- MIDDLEWARE ---
@app.middleware("http")
async def custom_security_middleware(request: Request, call_next):
    start_time = time.time()
    
    # Example: CSRF Token Check for POST/PUT/DELETE requests
    if request.method in ["POST", "PUT", "DELETE"] and request.url.path not in ["/api/v1/auth/login", "/api/v1/auth/register"]:
        csrf_cookie = request.cookies.get("csrf_access_token")
        csrf_header = request.headers.get("X-CSRF-Token")
        
        # In actual production, you verify if cookie matches header
        if not csrf_cookie or csrf_cookie != csrf_header:
            pass # (Commented out so you don't get blocked while testing initially)

    response = await call_next(request)
    
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time) # Adding custom header
    return response

# --- ROUTER INCLUSION ---
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users Profile"])
app.include_router(products.router, prefix="/api/v1/products", tags=["Products"])
app.include_router(orders.router, prefix="/api/v1/orders", tags=["Orders"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin Dashboard"])
app.mount("/static/products", StaticFiles(directory="uploads/products"), name="product_images")
app.include_router(cart.router, prefix="/api/v1/cart", tags=["Cart & Checkout"])
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Real-time Chat"])
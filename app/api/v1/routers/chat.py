from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
import json

from app.db.database import get_db
from app.models.interaction import ChatMessage
from app.services.websocket import manager
from app.core.security import settings
from jose import jwt, JWTError

router = APIRouter()

# --- WEBSOCKET AUTHENTICATION ---
async def get_user_from_token(token: str):
    """WebSocket connection ke time token verify karna"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload.get("sub") # returns username
    except JWTError:
        return None

# --- THE LIVE CHAT ENDPOINT ---
@router.websocket("/ws/{user_id}")
async def websocket_chat_endpoint(
    websocket: WebSocket, 
    user_id: int, 
    token: str = Query(...), # Token URL me aayega: ws://localhost:8000/.../ws/5?token=abc
    db: AsyncSession = Depends(get_db)
):
    # 1. Security Check
    username = await get_user_from_token(token)
    if not username:
        await websocket.close(code=1008) # Policy Violation
        return

    # 2. Connect User
    await manager.connect(websocket, user_id)
    
    try:
        # 3. Infinite loop to keep listening for new messages
        while True:
            # Frontend se data aayega (e.g., {"receiver_id": 2, "text": "Hi seller!"})
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            receiver_id = message_data.get("receiver_id")
            text = message_data.get("text")
            product_id = message_data.get("product_id") # Optional context
            
            # A) Database me save karna (Toh chat history bachi rahe)
            new_msg = ChatMessage(
                uuid=str(uuid.uuid4()),
                sender_id=user_id,
                receiver_id=receiver_id,
                product_id=product_id,
                room_id=f"room_{min(user_id, receiver_id)}_{max(user_id, receiver_id)}",
                text=text
            )
            db.add(new_msg)
            await db.commit()
            
            # B) Receiver ko live message deliver karna (Agar wo abhi app me online hai)
            delivery_payload = {
                "sender_id": user_id,
                "text": text,
                "timestamp": str(new_msg.id) # Ya actual datetime
            }
            await manager.send_personal_message(delivery_payload, receiver_id)

    except WebSocketDisconnect:
        # Jab user tab close kar dega
        manager.disconnect(user_id)
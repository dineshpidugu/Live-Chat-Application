from fastapi import FastAPI, Form, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates

app = FastAPI()
# from fastapi.staticfiles import StaticFiles

# app.mount("/static", StaticFiles(directory="static"), name="static")
details=dict({"123":"Dinesh","234":"Pidugu"})
messages=[]
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()
templates = Jinja2Templates(directory="template")

@app.websocket("/w")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # print(type(data))
            messages.append(data)
            await manager.broadcast(data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
@app.get("/")
def login(request: Request):
    return templates.TemplateResponse("login.html",{"request":request})
@app.post("/home")
def get_front(request: Request,name: str=Form(...)):
    print(details.get(name,"Unkown"))
    return templates.TemplateResponse("front.html", {"request": request,"messages": messages,"name": details.get(name, "Unknown")})
@app.get("/.well-known/appspecific/com.chrome.devtools.json")
async def devtools_dummy():
    return JSONResponse(content={})
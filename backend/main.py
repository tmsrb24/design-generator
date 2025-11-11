from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import torch
from diffusers import DiffusionPipeline
import io
import base64
import time
from sqlalchemy.orm import Session
from models import SessionLocal, Project, Generation, Base, engine
import google.generativeai as genai
import os
from PIL import Image

Base.metadata.create_all(bind=engine)

app = FastAPI()

# Nastavení CORS
origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Načtení modelu
try:
    pipe = DiffusionPipeline.from_pretrained(
        "stabilityai/stable-diffusion-xl-base-1.0",
        torch_dtype=torch.float16,
        use_safetokens=True,
        variant="fp16"
    )
    # Přesun modelu na GPU, pokud je k dispozici
    if torch.cuda.is_available():
        pipe = pipe.to("cuda")
    elif torch.backends.mps.is_available():
        pipe = pipe.to("mps")
    else:
        pipe = pipe.to("cpu")
    
    print("Base model loaded successfully.")

except Exception as e:
    print(f"Error loading model or LoRAs: {e}")
    pipe = None

# Gemini API Configuration
try:
    gemini_api_key = "AIzaSyCCrdkJniiQO_LAv_hlU6CzPSXxWbmbnAY"
    if not gemini_api_key:
        print("GEMINI_API_KEY environment variable not set.")
        gemini_model = None
        gemini_vision_model = None
    else:
        genai.configure(api_key=gemini_api_key)
        gemini_model = genai.GenerativeModel('gemini-2.0-flash')
        gemini_vision_model = genai.GenerativeModel('gemini-2.0-flash')
except Exception as e:
    print(f"Error configuring Gemini: {e}")
    gemini_model = None
    gemini_vision_model = None


class Prompt(BaseModel):
    prompt: str
    project_id: int = None
    quality: str = "standard"
    resolution: str = "1024x1024"

class ProjectCreate(BaseModel):
    name: str

class ChatMessage(BaseModel):
    message: str
    image: str = None

# API Endpoints for Projects
@app.post("/api/projects")
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    db_project = Project(name=project.name)
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@app.get("/api/projects")
def read_projects(db: Session = Depends(get_db)):
    return db.query(Project).all()

@app.get("/api/projects/{project_id}")
def read_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@app.post("/api/generate")
async def generate_image(prompt: Prompt, db: Session = Depends(get_db)):
    if pipe is None:
        raise HTTPException(status_code=500, detail="Image generation model not loaded.")

    try:
        quality_steps = {
            "standard": 20,
            "hd": 35,
            "ultra": 50
        }
        
        width, height = map(int, prompt.resolution.split('x'))
        
        start_time = time.time()
        image = pipe(
            prompt.prompt, 
            num_inference_steps=quality_steps.get(prompt.quality, 20),
            width=width,
            height=height
        ).images[0]
        end_time = time.time()
        
        generation_time = round(end_time - start_time, 2)
        
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        
        image_data = f"data:image/png;base64,{img_str}"

        if prompt.project_id:
            generation = Generation(prompt=prompt.prompt, image_path="base64_encoded", project_id=prompt.project_id)
            db.add(generation)
            db.commit()

        return {
            "image": image_data,
            "generation_time": generation_time
        }

    except Exception as e:
        print(f"Error generating image: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate image")

@app.post("/api/chat")
async def chat_with_gemini(message: ChatMessage):
    if not gemini_model or not gemini_vision_model:
        raise HTTPException(status_code=500, detail="Gemini models not configured.")
    
    try:
        if message.image:
            # RAG workflow with Gemini Vision
            image_data = base64.b64decode(message.image.split(',')[1])
            img = Image.open(io.BytesIO(image_data))
            response = gemini_vision_model.generate_content([message.message, img])
        else:
            # Standard chat
            response = gemini_model.generate_content(message.message)
            
        return {"reply": response.text}
    except Exception as e:
        print(f"Error with Gemini API: {e}")
        raise HTTPException(status_code=500, detail="Failed to get response from Gemini API.")

@app.get("/")
def read_root():
    return {"Hello": "World"}

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import GroomingService
from app.schemas.schemas import GroomingServiceOut, GroomingServiceCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[GroomingServiceOut])
def list_services(category: Optional[str] = None, is_active: Optional[bool] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(GroomingService)
    if category: q = q.filter(GroomingService.category == category)
    if is_active is not None: q = q.filter(GroomingService.is_active == is_active)
    return q.order_by(GroomingService.created_at.desc()).all()

@router.post("", response_model=GroomingServiceOut)
def create_service(data: GroomingServiceCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    s = GroomingService(**data.dict()); db.add(s); db.commit(); db.refresh(s); return s

@router.put("/{sid}", response_model=GroomingServiceOut)
def update_service(sid: int, data: GroomingServiceCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    s = db.query(GroomingService).filter(GroomingService.id == sid).first()
    if not s: raise HTTPException(status_code=404, detail="服务项目不存在")
    for k, v in data.dict().items(): setattr(s, k, v)
    db.commit(); db.refresh(s); return s

@router.delete("/{sid}")
def delete_service(sid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    s = db.query(GroomingService).filter(GroomingService.id == sid).first()
    if not s: raise HTTPException(status_code=404, detail="服务项目不存在")
    s.is_active = not s.is_active
    db.commit()
    return {"message": "服务项目已" + ("停用" if not s.is_active else "启用")}

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import GroomingOrder, Pet, GroomingService, Staff
from app.schemas.schemas import GroomingOrderOut, GroomingOrderCreate, GroomingOrderSettle
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[GroomingOrderOut])
def list_orders(status: Optional[str] = None, pet_id: Optional[int] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(GroomingOrder)
    if status: q = q.filter(GroomingOrder.status == status)
    if pet_id: q = q.filter(GroomingOrder.pet_id == pet_id)
    return q.order_by(GroomingOrder.created_at.desc()).all()

@router.get("/{oid}", response_model=GroomingOrderOut)
def get_order(oid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    o = db.query(GroomingOrder).filter(GroomingOrder.id == oid).first()
    if not o: raise HTTPException(status_code=404, detail="订单不存在")
    return o

@router.post("", response_model=GroomingOrderOut)
def create_order(data: GroomingOrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    pet = db.query(Pet).filter(Pet.id == data.pet_id).first()
    if not pet: raise HTTPException(status_code=404, detail="宠物不存在")
    service = db.query(GroomingService).filter(GroomingService.id == data.service_id).first()
    if not service: raise HTTPException(status_code=404, detail="服务项目不存在")
    staff = db.query(Staff).filter(Staff.id == data.staff_id).first()
    if not staff: raise HTTPException(status_code=404, detail="员工不存在")
    order = GroomingOrder(**data.dict(), status='pending')
    db.add(order); db.commit(); db.refresh(order); return order

@router.put("/{oid}", response_model=GroomingOrderOut)
def update_order(oid: int, data: GroomingOrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    o = db.query(GroomingOrder).filter(GroomingOrder.id == oid).first()
    if not o: raise HTTPException(status_code=404, detail="订单不存在")
    for k, v in data.dict().items(): setattr(o, k, v)
    db.commit(); db.refresh(o); return o

@router.post("/{oid}/start", response_model=GroomingOrderOut)
def start_order(oid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    o = db.query(GroomingOrder).filter(GroomingOrder.id == oid).first()
    if not o: raise HTTPException(status_code=404, detail="订单不存在")
    if o.status != 'pending':
        raise HTTPException(status_code=400, detail="只有待处理的订单可以开始服务")
    o.status = 'in_progress'
    o.start_time = datetime.now()
    db.commit(); db.refresh(o); return o

@router.post("/{oid}/finish", response_model=GroomingOrderOut)
def finish_order(oid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    o = db.query(GroomingOrder).filter(GroomingOrder.id == oid).first()
    if not o: raise HTTPException(status_code=404, detail="订单不存在")
    if o.status != 'in_progress':
        raise HTTPException(status_code=400, detail="只有进行中的订单可以标记完成")
    o.status = 'completed'
    o.finish_time = datetime.now()
    db.commit(); db.refresh(o); return o

@router.post("/{oid}/settle", response_model=GroomingOrderOut)
def settle_order(oid: int, data: GroomingOrderSettle, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    o = db.query(GroomingOrder).filter(GroomingOrder.id == oid).first()
    if not o: raise HTTPException(status_code=404, detail="订单不存在")
    if o.status != 'completed':
        raise HTTPException(status_code=400, detail="只有已完成的订单可以结算")
    o.paid_amount = data.paid_amount
    o.status = 'settled'
    db.commit(); db.refresh(o); return o

@router.delete("/{oid}")
def delete_order(oid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    o = db.query(GroomingOrder).filter(GroomingOrder.id == oid).first()
    if not o: raise HTTPException(status_code=404, detail="订单不存在")
    db.delete(o); db.commit()
    return {"message": "订单已删除"}

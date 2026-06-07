from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session, joinedload
from datetime import datetime
from typing import List, Optional
from app.core.database import get_db
from app.core.config import settings
from app.dependencies import get_current_user, require_role
from app.models import Order, Service, User, WorkerProfile, OrderReviewImage
from app.schemas import OrderCreate, OrderOut
import random
import os
import uuid

router = APIRouter(prefix="/orders", tags=["Orders"])

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'webp'}

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

def generate_order_no():
    return "HK" + datetime.now().strftime("%Y%m%d%H%M%S") + str(random.randint(100, 999))

def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def _sort_images(imgs):
    return sorted(imgs, key=lambda x: (x.sort_order or 0, x.id or 0))

@router.post("", response_model=OrderOut)
def create_order(data: OrderCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    svc = db.query(Service).filter(Service.id == data.service_id).first()
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    order = Order(
        order_no=generate_order_no(),
        customer_id=current_user.id,
        service_id=data.service_id,
        address=data.address,
        contact_name=data.contact_name or current_user.real_name,
        contact_phone=data.contact_phone or current_user.phone,
        service_date=data.service_date,
        remark=data.remark,
        price=svc.price,
        total_amount=svc.price,
        status="pending"
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    order.review_images = []
    return order

@router.get("/my", response_model=List[OrderOut])
def my_orders(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Order).options(joinedload(Order.review_images))
    if current_user.role == "customer":
        q = q.filter(Order.customer_id == current_user.id)
    elif current_user.role == "worker":
        q = q.filter(Order.worker_id == current_user.id)
    orders = q.order_by(Order.created_at.desc()).all()
    for o in orders:
        o.review_images = _sort_images(o.review_images or [])
    return orders

@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = db.query(Order).options(joinedload(Order.review_images)).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order.review_images = _sort_images(order.review_images or [])
    return order

@router.post("/{order_id}/review", response_model=OrderOut)
async def review_order(
    order_id: int,
    rating: int = Form(..., ge=1, le=5),
    review: Optional[str] = Form(None),
    images: Optional[List[UploadFile]] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).options(joinedload(Order.review_images)).filter(Order.id == order_id, Order.customer_id == current_user.id).first()
    if not order or order.status != "completed":
        raise HTTPException(status_code=400, detail="Can only review completed orders")
    if order.rating is not None:
        raise HTTPException(status_code=400, detail="Order already reviewed")

    image_list = images or []
    if len(image_list) > 3:
        raise HTTPException(status_code=400, detail="Maximum 3 images allowed")

    order.rating = rating
    order.review = review

    for idx, img in enumerate(image_list):
        fname = img.filename or ''
        if not allowed_file(fname):
            raise HTTPException(status_code=400, detail=f"Invalid image type: {fname}")
        ext = fname.rsplit('.', 1)[1].lower()
        unique_name = f"{uuid.uuid4().hex}.{ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, unique_name)
        content = await img.read()
        with open(file_path, "wb") as f:
            f.write(content)
        db_img = OrderReviewImage(
            order_id=order.id,
            image_url=f"{settings.UPLOAD_URL_PREFIX}/{unique_name}",
            sort_order=idx
        )
        db.add(db_img)

    db.commit()
    if order.worker_id:
        profile = db.query(WorkerProfile).filter(WorkerProfile.user_id == order.worker_id).first()
        if profile:
            all_ratings = [o.rating for o in db.query(Order).filter(Order.worker_id == order.worker_id, Order.rating != None).all()]
            profile.review_count = len(all_ratings)
            profile.rating = sum(all_ratings) / len(all_ratings) if all_ratings else 5.0
            db.commit()
    db.refresh(order)
    order.review_images = _sort_images(order.review_images or [])
    return order

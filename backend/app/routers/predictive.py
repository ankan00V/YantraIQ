# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any
from .. import models, auth
from ..database import get_db
from ..predictive import PredictiveEngine
from ..qr_generator import QRCodeGenerator

router = APIRouter(prefix="/predictive", tags=["predictive"])


@router.post("/analyze/{asset_id}", response_model=Dict[str, Any])
def analyze_asset_risk(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN, models.UserRole.MANAGER]))
):
    """
    Analyze an asset's risk level using predictive maintenance engine.
    Returns risk level, predicted failure date, and explanation.
    """
    engine = PredictiveEngine(db)
    risk_level, predicted_failure, explanation = engine.calculate_asset_risk(asset_id)
    
    # Update the asset
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    setattr(asset, 'risk_level', risk_level)
    setattr(asset, 'predicted_failure_date', predicted_failure)
    db.commit()
    
    return {
        "asset_id": asset_id,
        "risk_level": risk_level.value,
        "predicted_failure_date": predicted_failure.isoformat() if predicted_failure else None,
        "explanation": explanation
    }


@router.post("/analyze-all", response_model=Dict[str, Any])
def analyze_all_assets(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN]))
):
    """
    Run predictive analysis on all active assets.
    Admin only.
    """
    engine = PredictiveEngine(db)
    results = engine.update_all_asset_risks()
    return results


@router.post("/suggest-maintenance/{asset_id}", response_model=Dict[str, Any])
def suggest_maintenance(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN, models.UserRole.MANAGER]))
):
    """
    Get maintenance suggestion for a high-risk asset.
    """
    engine = PredictiveEngine(db)
    suggestion = engine.suggest_maintenance(asset_id)
    
    if not suggestion:
        return {
            "asset_id": asset_id,
            "suggestion": None,
            "message": "No maintenance suggestion needed or already scheduled"
        }
    
    return {
        "asset_id": asset_id,
        "suggestion": suggestion,
        "message": "Maintenance suggested based on risk analysis"
    }


@router.post("/generate-qr/{asset_id}")
def generate_qr_code(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN, models.UserRole.MANAGER]))
):
    """
    Generate or regenerate QR code for an asset.
    """
    generator = QRCodeGenerator()
    
    try:
        qr_path = generator.regenerate_qr_code(db, asset_id)
        return {
            "asset_id": asset_id,
            "qr_code_path": qr_path,
            "message": "QR code generated successfully"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate QR code: {str(e)}"
        )


@router.post("/generate-all-qr")
def generate_all_qr_codes(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([models.UserRole.ADMIN]))
):
    """
    Generate QR codes for all assets that don't have one.
    Admin only.
    """
    generator = QRCodeGenerator()
    results = generator.generate_all_qr_codes(db)
    return results


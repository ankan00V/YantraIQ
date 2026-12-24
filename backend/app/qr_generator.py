# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

"""
QR Code Generator for Assets

Generates QR codes for each asset that encode the asset ID.
QR codes are saved as PNG files and the path is stored in the database.
"""

import qrcode
import os
from pathlib import Path
from sqlalchemy.orm import Session
from . import models


class QRCodeGenerator:
    """Generate and manage QR codes for assets"""
    
    def __init__(self, output_dir: str = "static/qr_codes"):
        self.output_dir = output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    def generate_qr_code(self, asset_id: int, asset_serial: str) -> str:
        """
        Generate a QR code for an asset.
        
        Args:
            asset_id: The asset's database ID
            asset_serial: The asset's serial number
        
        Returns:
            Relative path to the generated QR code image
        """
        # QR code data: JSON with asset info
        qr_data = f"yantraiq://asset/{asset_id}"
        
        # Create QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        # Generate image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save to file
        filename = f"asset_{asset_id}_{asset_serial}.png"
        filepath = os.path.join(self.output_dir, filename)
        img.save(filepath)
        
        # Return relative path
        return f"/qr_codes/{filename}"
    
    def generate_all_qr_codes(self, db: Session) -> dict:
        """
        Generate QR codes for all assets that don't have one.
        
        Returns:
            Dictionary with generation statistics
        """
        assets = db.query(models.Asset).filter(
            models.Asset.qr_code_path.is_(None)
        ).all()
        
        generated = 0
        errors = []
        
        for asset in assets:
            try:
                qr_path = self.generate_qr_code(asset.id, asset.serial_number)  # type: ignore
                setattr(asset, 'qr_code_path', qr_path)
                generated += 1
            except Exception as e:
                errors.append({
                    "asset_id": asset.id,  # type: ignore
                    "error": str(e)
                })
        
        db.commit()
        
        return {
            "generated": generated,
            "errors": len(errors),
            "error_details": errors if errors else None
        }
    
    def regenerate_qr_code(self, db: Session, asset_id: int) -> str:
        """
        Regenerate QR code for a specific asset.
        
        Returns:
            Path to the new QR code
        """
        asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
        if not asset:
            raise ValueError(f"Asset {asset_id} not found")
        
        qr_path = self.generate_qr_code(asset_id, asset.serial_number)  # type: ignore
        setattr(asset, 'qr_code_path', qr_path)
        db.commit()
        
        return qr_path


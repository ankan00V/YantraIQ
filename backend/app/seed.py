# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from . import models, auth
from .database import SessionLocal, engine, Base
from .predictive import PredictiveEngine
from .qr_generator import QRCodeGenerator

# Create tables
Base.metadata.create_all(bind=engine)


def seed_database():
    db = SessionLocal()
    
    try:
        # Clear existing data
        db.query(models.UsageLog).delete()
        db.query(models.MaintenanceRecord).delete()
        db.query(models.ResourceBooking).delete()
        db.query(models.Asset).delete()
        db.query(models.Location).delete()
        db.query(models.User).delete()
        db.commit()
        
        print("Creating users...")
        # Create users
        users = [
            models.User(
                email="admin@yantraiq.com",
                full_name="Admin User",
                hashed_password=auth.get_password_hash("admin123"),
                role=models.UserRole.ADMIN,
                department="IT"
            ),
            models.User(
                email="manager@yantraiq.com",
                full_name="Fleet Manager",
                hashed_password=auth.get_password_hash("manager123"),
                role=models.UserRole.MANAGER,
                department="Operations"
            ),
            models.User(
                email="tech1@yantraiq.com",
                full_name="John Technician",
                hashed_password=auth.get_password_hash("tech123"),
                role=models.UserRole.TECHNICIAN,
                department="Maintenance"
            ),
            models.User(
                email="tech2@yantraiq.com",
                full_name="Sarah Engineer",
                hashed_password=auth.get_password_hash("tech123"),
                role=models.UserRole.TECHNICIAN,
                department="Maintenance"
            ),
            models.User(
                email="employee@yantraiq.com",
                full_name="Regular Employee",
                hashed_password=auth.get_password_hash("employee123"),
                role=models.UserRole.EMPLOYEE,
                department="Sales"
            ),
        ]
        db.add_all(users)
        db.commit()
        
        print("Creating locations...")
        # Create locations
        locations = [
            models.Location(name="Building A - Ground Floor", building="A", floor="Ground", description="Main production floor"),
            models.Location(name="Building A - First Floor", building="A", floor="1", description="Assembly area"),
            models.Location(name="Building B - Ground Floor", building="B", floor="Ground", description="Warehouse"),
            models.Location(name="Building B - Second Floor", building="B", floor="2", description="Office space"),
            models.Location(name="Building C - Ground Floor", building="C", floor="Ground", description="R&D Lab"),
        ]
        db.add_all(locations)
        db.commit()
        
        print("Creating assets...")
        # Asset categories and templates
        asset_templates = [
            # Manufacturing Equipment
            {"category": "Manufacturing Equipment", "names": ["CNC Machine", "Lathe", "Milling Machine", "Press", "Grinder"], "bookable": False},
            # Vehicles
            {"category": "Vehicles", "names": ["Forklift", "Delivery Van", "Truck", "Company Car"], "bookable": True},
            # HVAC Systems
            {"category": "HVAC Systems", "names": ["Air Conditioner", "Heating Unit", "Ventilation System"], "bookable": False},
            # IT Equipment
            {"category": "IT Equipment", "names": ["Server", "Network Switch", "Workstation", "Printer"], "bookable": False},
            # Meeting Rooms
            {"category": "Meeting Rooms", "names": ["Conference Room A", "Conference Room B", "Board Room", "Training Room"], "bookable": True},
        ]
        
        assets = []
        asset_id_counter = 1
        
        for template in asset_templates:
            for name in template["names"]:
                for i in range(random.randint(2, 4)):
                    purchase_date = datetime.utcnow() - timedelta(days=random.randint(180, 1800))
                    warranty_expiry = purchase_date + timedelta(days=random.randint(365, 1095))
                    
                    # Deliberately create some high-risk assets
                    is_high_risk = random.random() < 0.15
                    condition_score = random.uniform(30, 50) if is_high_risk else random.uniform(70, 100)
                    risk_level = models.RiskLevel.HIGH if is_high_risk else (
                        models.RiskLevel.MEDIUM if condition_score < 70 else models.RiskLevel.LOW
                    )
                    
                    # Set predicted failure for high-risk assets
                    predicted_failure = None
                    if is_high_risk:
                        predicted_failure = datetime.utcnow() + timedelta(days=random.randint(7, 30))
                    
                    asset = models.Asset(
                        name=f"{name} {chr(65 + i)}",
                        category=template["category"],
                        serial_number=f"YIQ-{template['category'][:3].upper()}-{asset_id_counter:04d}",
                        location_id=random.choice(locations).id,
                        department=random.choice(["Operations", "IT", "Facilities", "Production"]),
                        status=models.AssetStatus.IN_MAINTENANCE if is_high_risk and random.random() < 0.3 else models.AssetStatus.ACTIVE,
                        purchase_date=purchase_date,
                        warranty_expiry=warranty_expiry,
                        current_value=random.uniform(5000, 50000),
                        condition_score=condition_score,
                        risk_level=risk_level,
                        predicted_failure_date=predicted_failure,
                        is_bookable=template["bookable"]
                    )
                    assets.append(asset)
                    asset_id_counter += 1
        
        db.add_all(assets)
        db.commit()
        
        print(f"Created {len(assets)} assets")
        
        # Refresh assets to get IDs
        for asset in assets:
            db.refresh(asset)
        
        print("Creating usage logs...")
        # Create usage logs (90 days of history)
        usage_logs = []
        for asset in assets:
            if asset.category in ["Manufacturing Equipment", "Vehicles", "HVAC Systems"]:
                # Generate 90 days of usage data
                for day in range(90):
                    timestamp = datetime.utcnow() - timedelta(days=90-day)
                    
                    # High-risk assets have increasing stress indicators
                    if asset.risk_level == models.RiskLevel.HIGH:
                        base_temp = 60 + (day * 0.3)  # Temperature increases over time
                        base_vibration = 2.0 + (day * 0.02)
                    else:
                        base_temp = random.uniform(40, 60)
                        base_vibration = random.uniform(0.5, 2.0)
                    
                    log = models.UsageLog(
                        asset_id=asset.id,
                        timestamp=timestamp,
                        runtime_hours=random.uniform(6, 12),
                        cycles=random.randint(50, 200),
                        temperature=base_temp + random.uniform(-5, 5),
                        vibration=base_vibration + random.uniform(-0.2, 0.2)
                    )
                    usage_logs.append(log)
        
        db.add_all(usage_logs)
        db.commit()
        print(f"Created {len(usage_logs)} usage logs")
        
        print("Creating maintenance records...")
        # Create maintenance records
        maintenance_records = []
        for asset in assets:
            # Past maintenance
            for i in range(random.randint(1, 3)):
                scheduled = datetime.utcnow() - timedelta(days=random.randint(30, 180))
                completed = scheduled + timedelta(days=random.randint(1, 3))
                
                record = models.MaintenanceRecord(
                    asset_id=asset.id,
                    technician_id=random.choice([users[2].id, users[3].id]),
                    maintenance_type=random.choice(["preventive", "corrective"]),
                    description=f"Routine maintenance for {asset.name}",
                    scheduled_date=scheduled,
                    completed_date=completed,
                    cost=random.uniform(200, 2000),
                    status="completed",
                    notes="Maintenance completed successfully"
                )
                maintenance_records.append(record)
            
            # Upcoming maintenance for high-risk assets
            if asset.risk_level == models.RiskLevel.HIGH:
                scheduled = datetime.utcnow() + timedelta(days=random.randint(1, 14))
                record = models.MaintenanceRecord(
                    asset_id=asset.id,
                    technician_id=random.choice([users[2].id, users[3].id]),
                    maintenance_type="predictive",
                    description=f"Predictive maintenance - High risk detected for {asset.name}",
                    scheduled_date=scheduled,
                    cost=random.uniform(500, 3000),
                    status="scheduled"
                )
                maintenance_records.append(record)
        
        db.add_all(maintenance_records)
        db.commit()
        print(f"Created {len(maintenance_records)} maintenance records")
        
        print("Creating resource bookings...")
        # Create bookings for bookable assets
        bookings = []
        bookable_assets = [a for a in assets if a.is_bookable]
        
        for asset in bookable_assets:
            # Past bookings
            for i in range(random.randint(2, 5)):
                start = datetime.utcnow() - timedelta(days=random.randint(1, 30), hours=random.randint(8, 16))
                end = start + timedelta(hours=random.randint(1, 4))
                
                booking = models.ResourceBooking(
                    asset_id=asset.id,
                    user_id=random.choice([users[1].id, users[4].id]),
                    start_time=start,
                    end_time=end,
                    purpose=random.choice([
                        "Team meeting",
                        "Client presentation",
                        "Training session",
                        "Delivery run",
                        "Site visit"
                    ]),
                    status=models.BookingStatus.COMPLETED,
                    approved_by_id=users[1].id
                )
                bookings.append(booking)
            
            # Future bookings
            for i in range(random.randint(1, 3)):
                start = datetime.utcnow() + timedelta(days=random.randint(1, 14), hours=random.randint(8, 16))
                end = start + timedelta(hours=random.randint(1, 4))
                
                booking = models.ResourceBooking(
                    asset_id=asset.id,
                    user_id=random.choice([users[1].id, users[4].id]),
                    start_time=start,
                    end_time=end,
                    purpose=random.choice([
                        "Team meeting",
                        "Client presentation",
                        "Training session",
                        "Delivery run",
                        "Site visit"
                    ]),
                    status=random.choice([models.BookingStatus.APPROVED, models.BookingStatus.PENDING]),
                    approved_by_id=users[1].id if random.random() > 0.3 else None
                )
                bookings.append(booking)
        
        db.add_all(bookings)
        db.commit()
        print(f"Created {len(bookings)} bookings")
        
        print("\n🔮 Running predictive analysis...")
        # Run predictive analysis on all assets
        engine = PredictiveEngine(db)
        analysis_results = engine.update_all_asset_risks()
        print(f"   Analyzed {analysis_results['updated']} assets")
        print(f"   High risk: {analysis_results['high_risk']}")
        print(f"   Medium risk: {analysis_results['medium_risk']}")
        print(f"   Low risk: {analysis_results['low_risk']}")
        
        print("\n📱 Generating QR codes...")
        # Generate QR codes for all assets
        qr_generator = QRCodeGenerator()
        qr_results = qr_generator.generate_all_qr_codes(db)
        print(f"   Generated {qr_results['generated']} QR codes")
        if qr_results['errors'] > 0:
            print(f"   Errors: {qr_results['errors']}")
        
        print("\n✅ Database seeded successfully!")
        print("\nTest Credentials:")
        print("Admin: admin@yantraiq.com / admin123")
        print("Manager: manager@yantraiq.com / manager123")
        print("Technician: tech1@yantraiq.com / tech123")
        print("Employee: employee@yantraiq.com / employee123")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()


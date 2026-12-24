# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

"""
Predictive Maintenance Engine

Uses statistical analysis over usage telemetry to calculate risk scores
and predict asset failure dates. Explainable, not black-box.
"""

from datetime import datetime, timedelta
from typing import Optional, Tuple
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models


class PredictiveEngine:
    """
    Predictive maintenance engine using rolling z-score analysis
    over usage telemetry (temperature, vibration, runtime).
    """
    
    # Thresholds for risk classification
    Z_SCORE_MEDIUM_THRESHOLD = 1.5
    Z_SCORE_HIGH_THRESHOLD = 2.0
    CONSECUTIVE_BREACH_DAYS = 3
    MAINTENANCE_GAP_DAYS_WARNING = 90
    MAINTENANCE_GAP_DAYS_CRITICAL = 180
    
    def __init__(self, db: Session):
        self.db = db
    
    def calculate_asset_risk(self, asset_id: int) -> Tuple[models.RiskLevel, Optional[datetime], dict]:
        """
        Calculate risk level and predicted failure date for an asset.
        
        Returns:
            (risk_level, predicted_failure_date, explanation_dict)
        """
        asset = self.db.query(models.Asset).filter(models.Asset.id == asset_id).first()
        if not asset:
            return models.RiskLevel.LOW, None, {"error": "Asset not found"}
        
        # Get usage logs for last 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        usage_logs = self.db.query(models.UsageLog).filter(
            models.UsageLog.asset_id == asset_id,
            models.UsageLog.timestamp >= thirty_days_ago
        ).order_by(models.UsageLog.timestamp.desc()).all()
        
        if len(usage_logs) < 7:
            # Not enough data for prediction
            return models.RiskLevel.LOW, None, {
                "reason": "insufficient_data",
                "data_points": len(usage_logs)
            }
        
        # Extract metrics
        temperatures = [log.temperature for log in usage_logs if log.temperature is not None]
        vibrations = [log.vibration for log in usage_logs if log.vibration is not None]
        runtime_hours = [log.runtime_hours for log in usage_logs]
        
        explanation = {
            "data_points": len(usage_logs),
            "analysis_period_days": 30,
            "factors": []
        }
        
        risk_score = 0
        
        # Factor 1: Temperature z-score analysis
        if len(temperatures) >= 7:
            temp_mean = np.mean(temperatures)
            temp_std = np.std(temperatures)
            
            if temp_std > 0:
                recent_temps = temperatures[:7]  # Last 7 readings
                temp_z_scores = [(t - temp_mean) / temp_std for t in recent_temps]
                avg_z_score = np.mean([abs(z) for z in temp_z_scores])
                
                consecutive_breaches = sum(1 for z in temp_z_scores if abs(z) > self.Z_SCORE_HIGH_THRESHOLD)
                
                if consecutive_breaches >= self.CONSECUTIVE_BREACH_DAYS:
                    risk_score += 40
                    explanation["factors"].append({
                        "factor": "temperature_anomaly",
                        "severity": "high",
                        "z_score": round(avg_z_score, 2),
                        "consecutive_breaches": consecutive_breaches,
                        "mean": round(temp_mean, 2),
                        "recent_avg": round(np.mean(recent_temps), 2)
                    })
                elif avg_z_score > self.Z_SCORE_MEDIUM_THRESHOLD:
                    risk_score += 20
                    explanation["factors"].append({
                        "factor": "temperature_elevated",
                        "severity": "medium",
                        "z_score": round(avg_z_score, 2)
                    })
        
        # Factor 2: Vibration z-score analysis
        if len(vibrations) >= 7:
            vib_mean = np.mean(vibrations)
            vib_std = np.std(vibrations)
            
            if vib_std > 0:
                recent_vibs = vibrations[:7]
                vib_z_scores = [(v - vib_mean) / vib_std for v in recent_vibs]
                avg_z_score = np.mean([abs(z) for z in vib_z_scores])
                
                consecutive_breaches = sum(1 for z in vib_z_scores if abs(z) > self.Z_SCORE_HIGH_THRESHOLD)
                
                if consecutive_breaches >= self.CONSECUTIVE_BREACH_DAYS:
                    risk_score += 30
                    explanation["factors"].append({
                        "factor": "vibration_anomaly",
                        "severity": "high",
                        "z_score": round(avg_z_score, 2),
                        "consecutive_breaches": consecutive_breaches
                    })
                elif avg_z_score > self.Z_SCORE_MEDIUM_THRESHOLD:
                    risk_score += 15
                    explanation["factors"].append({
                        "factor": "vibration_elevated",
                        "severity": "medium",
                        "z_score": round(avg_z_score, 2)
                    })
        
        # Factor 3: Maintenance gap analysis
        last_maintenance = self.db.query(models.MaintenanceRecord).filter(
            models.MaintenanceRecord.asset_id == asset_id,
            models.MaintenanceRecord.status == "completed"
        ).order_by(models.MaintenanceRecord.completed_date.desc()).first()
        
        if last_maintenance and last_maintenance.completed_date:
            days_since_maintenance = (datetime.utcnow() - last_maintenance.completed_date).days
            
            if days_since_maintenance > self.MAINTENANCE_GAP_DAYS_CRITICAL:
                risk_score += 20
                explanation["factors"].append({
                    "factor": "maintenance_overdue",
                    "severity": "high",
                    "days_since_last": days_since_maintenance
                })
            elif days_since_maintenance > self.MAINTENANCE_GAP_DAYS_WARNING:
                risk_score += 10
                explanation["factors"].append({
                    "factor": "maintenance_due",
                    "severity": "medium",
                    "days_since_last": days_since_maintenance
                })
        else:
            # No maintenance history
            risk_score += 15
            explanation["factors"].append({
                "factor": "no_maintenance_history",
                "severity": "medium"
            })
        
        # Factor 4: Runtime accumulation
        total_runtime = sum(runtime_hours)
        avg_daily_runtime = total_runtime / len(usage_logs) if usage_logs else 0
        
        if avg_daily_runtime > 10:  # Heavy usage
            risk_score += 10
            explanation["factors"].append({
                "factor": "heavy_usage",
                "severity": "low",
                "avg_daily_runtime": round(avg_daily_runtime, 2)
            })
        
        # Determine risk level
        if risk_score >= 60:
            risk_level = models.RiskLevel.HIGH
            # Predict failure in 7-30 days based on severity
            days_to_failure = max(7, 30 - (risk_score - 60))
            predicted_failure = datetime.utcnow() + timedelta(days=days_to_failure)
        elif risk_score >= 30:
            risk_level = models.RiskLevel.MEDIUM
            # Predict failure in 30-90 days
            days_to_failure = max(30, 90 - (risk_score - 30))
            predicted_failure = datetime.utcnow() + timedelta(days=days_to_failure)
        else:
            risk_level = models.RiskLevel.LOW
            predicted_failure = None
        
        explanation["risk_score"] = risk_score
        explanation["risk_level"] = risk_level.value
        
        return risk_level, predicted_failure, explanation
    
    def update_all_asset_risks(self) -> dict:
        """
        Update risk levels for all active assets.
        Returns summary statistics.
        """
        assets = self.db.query(models.Asset).filter(
            models.Asset.status == models.AssetStatus.ACTIVE
        ).all()
        
        updated = 0
        high_risk_count = 0
        medium_risk_count = 0
        low_risk_count = 0
        
        for asset in assets:
            risk_level, predicted_failure, explanation = self.calculate_asset_risk(asset.id)
            
            # Update asset
            setattr(asset, 'risk_level', risk_level)
            setattr(asset, 'predicted_failure_date', predicted_failure)
            
            # Update condition score based on risk
            if risk_level == models.RiskLevel.HIGH:
                setattr(asset, 'condition_score', min(50, asset.condition_score))
                high_risk_count += 1
            elif risk_level == models.RiskLevel.MEDIUM:
                setattr(asset, 'condition_score', min(70, asset.condition_score))
                medium_risk_count += 1
            else:
                low_risk_count += 1
            
            updated += 1
        
        self.db.commit()
        
        return {
            "updated": updated,
            "high_risk": high_risk_count,
            "medium_risk": medium_risk_count,
            "low_risk": low_risk_count
        }
    
    def suggest_maintenance(self, asset_id: int) -> Optional[dict]:
        """
        Suggest maintenance for a high-risk asset.
        Returns suggested maintenance record data or None.
        """
        asset = self.db.query(models.Asset).filter(models.Asset.id == asset_id).first()
        if not asset or asset.risk_level != models.RiskLevel.HIGH:
            return None
        
        # Check if maintenance already scheduled
        existing = self.db.query(models.MaintenanceRecord).filter(
            models.MaintenanceRecord.asset_id == asset_id,
            models.MaintenanceRecord.status == "scheduled",
            models.MaintenanceRecord.scheduled_date >= datetime.utcnow()
        ).first()
        
        if existing:
            return None  # Already scheduled
        
        # Suggest maintenance in 3-7 days
        suggested_date = datetime.utcnow() + timedelta(days=5)
        
        return {
            "asset_id": asset_id,
            "maintenance_type": "predictive",
            "description": f"Predictive maintenance recommended for {asset.name} due to elevated risk indicators",
            "scheduled_date": suggested_date,
            "cost": 0.0,  # To be estimated
            "status": "scheduled"
        }


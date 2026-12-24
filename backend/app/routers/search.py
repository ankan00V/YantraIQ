# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

"""
Natural language search router
Simple keyword-based search with intelligent filtering
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional
from ..database import get_db
from ..models import Asset, User, UserRole
from ..schemas import AssetListResponse
from ..auth import get_current_user
import re

router = APIRouter(tags=["search"])


def parse_search_query(query: str) -> dict:
    """
    Parse natural language query into structured filters
    Examples:
    - "high risk assets" -> risk_level=high
    - "assets in Building 2" -> location contains "Building 2"
    - "show me pumps" -> category contains "pump"
    - "critical temperature" -> high risk + temperature issues
    """
    query_lower = query.lower()
    filters = {}
    
    # Risk level detection
    if any(word in query_lower for word in ['high risk', 'critical', 'urgent', 'failing']):
        filters['risk_level'] = 'high'
    elif any(word in query_lower for word in ['medium risk', 'warning', 'elevated']):
        filters['risk_level'] = 'medium'
    elif any(word in query_lower for word in ['low risk', 'healthy', 'good condition']):
        filters['risk_level'] = 'low'
    
    # Status detection
    if any(word in query_lower for word in ['active', 'running', 'operational']):
        filters['status'] = 'active'
    elif any(word in query_lower for word in ['maintenance', 'repair', 'servicing']):
        filters['status'] = 'in_maintenance'
    elif any(word in query_lower for word in ['retired', 'decommissioned', 'inactive']):
        filters['status'] = 'retired'
    
    # Location extraction (look for "in [location]" or "at [location]")
    location_patterns = [
        r'in\s+([A-Za-z0-9\s]+?)(?:\s+(?:with|that|and|$))',
        r'at\s+([A-Za-z0-9\s]+?)(?:\s+(?:with|that|and|$))',
        r'location\s+([A-Za-z0-9\s]+?)(?:\s+(?:with|that|and|$))'
    ]
    for pattern in location_patterns:
        match = re.search(pattern, query_lower)
        if match:
            filters['location'] = match.group(1).strip()
            break
    
    # Category/type extraction
    categories = ['pump', 'compressor', 'generator', 'hvac', 'conveyor', 'motor', 'turbine', 'boiler']
    for category in categories:
        if category in query_lower:
            filters['category'] = category
            break
    
    # Department extraction
    departments = ['production', 'maintenance', 'facilities', 'operations', 'engineering']
    for dept in departments:
        if dept in query_lower:
            filters['department'] = dept
            break
    
    # Condition score detection
    if any(word in query_lower for word in ['poor condition', 'low score', 'degraded']):
        filters['condition_threshold'] = 40
        filters['condition_operator'] = 'lt'
    elif any(word in query_lower for word in ['good condition', 'high score', 'excellent']):
        filters['condition_threshold'] = 80
        filters['condition_operator'] = 'gt'
    
    # Search term (remaining words after removing common words)
    common_words = {'show', 'me', 'find', 'get', 'list', 'all', 'the', 'with', 'that', 'have', 'in', 'at', 'and', 'or'}
    search_terms = [word for word in query_lower.split() if word not in common_words and len(word) > 2]
    if search_terms:
        filters['search_term'] = ' '.join(search_terms)
    
    return filters


@router.get("/search", response_model=List[AssetListResponse])
def natural_language_search(
    q: str = Query(..., description="Natural language search query"),
    limit: int = Query(50, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Natural language search for assets
    
    Examples:
    - "show me high risk assets"
    - "find pumps in Building 2"
    - "critical assets in production"
    - "assets with poor condition"
    - "active generators"
    """
    # Parse the query
    filters = parse_search_query(q)
    
    # Build query
    query = db.query(Asset)
    
    # Apply filters
    if 'risk_level' in filters:
        query = query.filter(Asset.risk_level == filters['risk_level'])
    
    if 'status' in filters:
        query = query.filter(Asset.status == filters['status'])
    
    if 'location' in filters:
        query = query.filter(Asset.location.ilike(f"%{filters['location']}%"))
    
    if 'category' in filters:
        query = query.filter(Asset.category.ilike(f"%{filters['category']}%"))
    
    if 'department' in filters:
        query = query.filter(Asset.department.ilike(f"%{filters['department']}%"))
    
    if 'condition_threshold' in filters:
        if filters.get('condition_operator') == 'lt':
            query = query.filter(Asset.condition_score < filters['condition_threshold'])
        elif filters.get('condition_operator') == 'gt':
            query = query.filter(Asset.condition_score > filters['condition_threshold'])
    
    # General search term (search across name, serial number, description)
    if 'search_term' in filters:
        search_term = filters['search_term']
        query = query.filter(
            or_(
                Asset.name.ilike(f"%{search_term}%"),
                Asset.serial_number.ilike(f"%{search_term}%"),
                Asset.category.ilike(f"%{search_term}%")
            )
        )
    
    # Execute query
    assets = query.limit(limit).all()
    
    return assets


@router.get("/search/suggestions")
def get_search_suggestions(
    current_user: User = Depends(get_current_user)
):
    """
    Get example search queries for users
    """
    return {
        "suggestions": [
            "show me high risk assets",
            "find assets in Building 2",
            "critical pumps in production",
            "assets with poor condition",
            "active generators",
            "maintenance required",
            "healthy assets in facilities",
            "compressors needing attention"
        ],
        "tips": [
            "Use natural language like 'show me' or 'find'",
            "Specify risk level: high, medium, low",
            "Mention location: 'in Building 2', 'at warehouse'",
            "Filter by type: pumps, generators, compressors",
            "Combine filters: 'high risk pumps in production'"
        ]
    }


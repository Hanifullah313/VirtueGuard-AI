from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

class Status(str, Enum):
    FUNCTIONAL = "Functional"
    BROKEN = "Broken"
    MISSING = "Missing"
    UNKNOWN = "Unknown"

class Equipment(BaseModel):
    name: str = Field(..., description="Name of the specific machine or equipment")
    status: Status = Field(..., description="Operational status of the equipment")
    count: Optional[int] = Field(None, description="Number of units available")
    description: Optional[str] = Field(None, description="Additional context or details")

class Staffing(BaseModel):
    role: str = Field(..., description="Job title or expertise area (e.g., 'Surgeon', 'Nurse')")
    count: Optional[int] = Field(None, description="Number of staff with this expertise")
    expertise: Optional[str] = Field(None, description="Specific expertise details")

class Procedure(BaseModel):
    name: str = Field(..., description="Name of the medical treatment or procedure")
    status: Status = Field(..., description="Availability status (usually Functional if performed)")

class SuspiciousClaim(BaseModel):
    claim: str = Field(..., description="The contradictory or suspicious statement")
    reason: str = Field(..., description="Explanation of why it is flagged as suspicious")

class InfrastructureType(str, Enum):
    POWER = "Power"
    WATER = "Water"
    SANITATION = "Sanitation"
    OTHER = "Other"

class Infrastructure(BaseModel):
    type: InfrastructureType = Field(..., description="Type of infrastructure")
    status: Status = Field(..., description="Operational status")
    description: Optional[str] = Field(None, description="Details about the infrastructure")

class Location(BaseModel):
    region: Optional[str] = Field(None, description="Region of the facility")
    city: Optional[str] = Field(None, description="City or town of the facility")
    coordinates: Optional[str] = Field(None, description="GPS coordinates if available")

class MedicalCapabilities(BaseModel):
    facility_name: str = Field(..., description="Name of the medical facility")
    location: Optional[Location] = Field(None, description="Location details")
    equipment: List[Equipment] = Field(default_factory=list, description="List of medical equipment")
    staffing: List[Staffing] = Field(default_factory=list, description="List of medical staffing")
    procedures: List[Procedure] = Field(default_factory=list, description="List of medical procedures")
    infrastructure: List[Infrastructure] = Field(default_factory=list, description="List of infrastructure details")
    suspicious_claims: List[SuspiciousClaim] = Field(default_factory=list, description="List of flagged suspicious claims")

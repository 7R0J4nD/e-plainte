from pydantic import BaseModel
from typing import Optional, List

class GeoBase(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True

class RegionOut(GeoBase):
    pass

class PrefectureOut(GeoBase):
    region_id: int

class CityOut(GeoBase):
    pre_id: int

class DistrictOut(GeoBase):
    city_id: int
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class LocationCreate(GeoBase):
    parent_id: int
from pydantic import BaseModel, ConfigDict, Field, model_validator


class GeoRadiusSearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    latitude: float = Field(description="Широта точки в градусах [-90..90].")
    longitude: float = Field(description="Долгота точки в градусах [-180..180].")
    radius_m: float = Field(description="Радиус в метрах (> 0).", gt=0)


class GeoRectangleSearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    min_lat: float = Field(description="Минимальная широта прямоугольника.")
    min_lon: float = Field(description="Минимальная долгота прямоугольника.")
    max_lat: float = Field(description="Максимальная широта прямоугольника.")
    max_lon: float = Field(description="Максимальная долгота прямоугольника.")

    @model_validator(mode="after")
    def _check_ranges(self) -> "GeoRectangleSearchRequest":
        if self.max_lat < self.min_lat:
            raise ValueError("max_lat must be >= min_lat")
        if self.max_lon < self.min_lon:
            raise ValueError("max_lon must be >= min_lon")
        return self


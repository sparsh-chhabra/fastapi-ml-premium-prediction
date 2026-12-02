from pydantic import BaseModel , Field , computed_field , field_validator
from typing import Literal , Annotated 
from config.city_tier import tier_1_cities , tier_2_cities

#pydantic model to validate incoming data 
class UserInput(BaseModel):
    
    age: Annotated[int, Field(..., gt=0 ,lt=120 ,description="Age of the user")]
    weight: Annotated[float, Field(..., gt=0,description="Weight of the user")]
    height: Annotated[float, Field(..., gt=0,lt=2.5,description="Height of the user")]
    income_lpa:  Annotated[float, Field(..., gt=0,description="Annual Salary of the user in LPA")]
    smoker:  Annotated[bool, Field(...,description="DO user smoke?")]
    city:  Annotated[str, Field(...,description="City user lives in")]
    occupation:  Annotated[Literal['retired','freelancer','student','government_job','business_owner','unemployed','private_job'], Field(...,description="Occupation of the user")]

    @field_validator('city')
    @classmethod
    def normalize_city(cls, v) -> str:
        v =v.strip().title()
        return v
    
    @computed_field    
    @property
    def BMI(self) -> float:
        return self.weight / (self.height**2)

    @computed_field
    @property
    def style_risk(self) -> str:
        if self.smoker and self.BMI > 30:
            return "high"
        elif self.smoker or self.BMI > 27:
            return "medium"
        else:
            return "low"
        
    @computed_field
    @property
    def age_group(self) -> str:
        if self.age < 25:
            return "Young"
        elif self.age < 45:
            return "Adult"
        elif self.age < 60:
            return "Middle_Aged"
        return "Senior"

    @computed_field 
    @property 
    def city_tier(self) -> int:
        if self.city in tier_1_cities:
            return 1
        elif self.city in tier_2_cities:
            return 2
        else:
            return 3
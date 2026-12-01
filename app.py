from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel , Field , computed_field 
from typing import Literal , Annotated
import pickle 
import pandas as pd 

#Import the ml model 
with open('model.pkl','rb') as f:
    model = pickle.load(f)
    
app = FastAPI()

tier_1_cities = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune"]
tier_2_cities = [
    "Jaipur", "Chandigarh", "Indore", "Lucknow", "Patna", "Ranchi", "Visakhapatnam", "Coimbatore",
    "Bhopal", "Nagpur", "Vadodara", "Surat", "Rajkot", "Jodhpur", "Raipur", "Amritsar", "Varanasi",
    "Agra", "Dehradun", "Mysore", "Jabalpur", "Guwahati", "Thiruvananthapuram", "Ludhiana", "Nashik",
    "Allahabad", "Udaipur", "Aurangabad", "Hubli", "Belgaum", "Salem", "Vijayawada", "Tiruchirappalli",
    "Bhavnagar", "Gwalior", "Dhanbad", "Bareilly", "Aligarh", "Gaya", "Kozhikode", "Warangal",
    "Kolhapur", "Bilaspur", "Jalandhar", "Noida", "Guntur", "Asansol", "Siliguri"
]

#pydantic model to validate incoming data 
class UserInput(BaseModel):
    
    age: Annotated[int, Field(..., gt=0 ,lt=120 ,description="Age of the user")]
    weight: Annotated[float, Field(..., gt=0,description="Weight of the user")]
    height: Annotated[float, Field(..., gt=0,lt=2.5,description="Height of the user")]
    income_lpa:  Annotated[float, Field(..., gt=0,description="Annual Salary of the user in LPA")]
    smoker:  Annotated[bool, Field(...,description="DO user smoke?")]
    city:  Annotated[str, Field(...,description="City user lives in")]
    occupation:  Annotated[Literal['retired','freelancer','student','government_job','business_owner','unemployed','private_job'], Field(...,description="Occupation of the user")]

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
    
@app.post("/predict")
def predict_premium(data:UserInput):
    
    input_df = pd.DataFrame([{
        'BMI': data.BMI,
        'age_group': data.age_group,
        'lifestack_risk': data.style_risk,
        'City_tier': data.city_tier,
        'income_lpa': data.income_lpa,
        'occupation': data.occupation
    }])
    
    prediction = model.predict(input_df)[0]
    
    return JSONResponse(status_code=200, content={"predicted_premium": prediction})

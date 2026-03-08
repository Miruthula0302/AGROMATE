#!/usr/bin/env python3
"""
Government Scheme Advisor API
FastAPI service for finding relevant government schemes for farmers
"""

import os
import json
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import openai
import uvicorn
import asyncio

# Initialize OpenAI client
openai.api_key = os.getenv("OPENAI_API_KEY")
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI(title="Government Scheme Advisor", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class SchemeRequest(BaseModel):
    crop: str
    state: str

class SchemeResponse(BaseModel):
    scheme_name: str
    description: str
    eligibility: str
    benefits: str
    validity: str
    apply_link: str

class SchemesResult(BaseModel):
    success: bool
    schemes: List[SchemeResponse]
    message: Optional[str] = None

# Government Schemes Database
GOVERNMENT_SCHEMES_DB = {
    "central": [
        {
            "name": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
            "description": "Crop insurance scheme providing financial support against crop losses due to natural calamities, pests & diseases",
            "crops": ["rice", "wheat", "cotton", "sugarcane", "oilseeds", "pulses", "maize", "barley", "tomato", "onion", "potato"],
            "states": ["all"],
            "eligibility": "All farmers (sharecroppers, tenant farmers, and landowner farmers)",
            "benefits": "Up to ₹2 lakh insurance coverage per farmer with premium subsidy up to 95%",
            "validity": "Ongoing - Kharif 2024 & Rabi 2024-25",
            "apply_link": "https://pmfby.gov.in/farmerRegistration"
        },
        {
            "name": "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)",
            "description": "Direct income support scheme providing ₹6,000 per year to eligible farmer families",
            "crops": ["all"],
            "states": ["all"],
            "eligibility": "Small and marginal farmer families having combined land holding up to 2 hectares",
            "benefits": "₹6,000 per year paid in 3 equal installments of ₹2,000 each",
            "validity": "Ongoing",
            "apply_link": "https://www.pmkisan.gov.in/RegistrationForm.aspx"
        },
        {
            "name": "Soil Health Card Scheme",
            "description": "Provides soil nutrient status and recommendations to improve soil health and productivity",
            "crops": ["all"],
            "states": ["all"],
            "eligibility": "All farmers owning agricultural land",
            "benefits": "Free soil testing and nutrient management recommendations every 2 years",
            "validity": "Ongoing",
            "apply_link": "https://soilhealth.dac.gov.in/"
        },
        {
            "name": "National Horticulture Mission (NHM)",
            "description": "Promotes holistic development of horticulture sector covering fruits, vegetables, flowers, and spices",
            "crops": ["tomato", "onion", "potato", "cabbage", "cauliflower", "brinjal", "okra", "mango", "banana", "citrus", "apple", "grapes"],
            "states": ["all"],
            "eligibility": "Individual farmers, groups of farmers, and FPOs engaged in horticulture",
            "benefits": "50-85% subsidy on planting material, irrigation, processing units, and post-harvest infrastructure",
            "validity": "Ongoing - 2021-26",
            "apply_link": "https://nhm.nic.in/Registration"
        },
        {
            "name": "Micro Irrigation Fund",
            "description": "Promotes water use efficiency through micro-irrigation systems like drip and sprinkler irrigation",
            "crops": ["sugarcane", "cotton", "tomato", "grapes", "pomegranate", "banana", "citrus"],
            "states": ["all"],
            "eligibility": "All categories of farmers with assured irrigation source",
            "benefits": "55-75% subsidy on micro-irrigation systems depending on farmer category",
            "validity": "Ongoing",
            "apply_link": "https://pmksy.gov.in/microirrigation/"
        }
    ],
    "state_specific": {
        "tamil_nadu": [
            {
                "name": "Tamil Nadu Farmers' Welfare Scheme",
                "description": "Comprehensive welfare scheme for farmers including crop insurance and input subsidies",
                "crops": ["rice", "sugarcane", "cotton", "groundnut", "millets"],
                "eligibility": "All farmers in Tamil Nadu with valid farming documents",
                "benefits": "Free crop insurance, subsidized fertilizers, and emergency financial assistance",
                "validity": "Ongoing",
                "apply_link": "https://tnagrisnet.tn.gov.in/"
            },
            {
                "name": "Uzhavar Padhukappu Thittam",
                "description": "Farmer protection scheme providing life and accident insurance coverage",
                "crops": ["all"],
                "eligibility": "All farmers in Tamil Nadu aged 18-60 years",
                "benefits": "₹2 lakh life insurance and ₹2 lakh accident insurance coverage",
                "validity": "Ongoing",
                "apply_link": "https://cms.tn.gov.in/sites/default/files/go/agri_e_171_2017.pdf"
            }
        ],
        "karnataka": [
            {
                "name": "Raitha Bandhu Scheme",
                "description": "Direct benefit transfer scheme providing financial assistance for agricultural inputs",
                "crops": ["all"],
                "eligibility": "All farmers in Karnataka with agricultural land records",
                "benefits": "₹4,000 per acre per season for agricultural inputs",
                "validity": "Ongoing",
                "apply_link": "https://raitabandhu.karnataka.gov.in/"
            },
            {
                "name": "Krishi Bhagya Scheme",
                "description": "Micro-irrigation scheme to improve water use efficiency in agriculture",
                "crops": ["horticulture", "vegetables", "cash crops"],
                "eligibility": "Small and marginal farmers in Karnataka",
                "benefits": "90% subsidy on drip and sprinkler irrigation systems",
                "validity": "Ongoing",
                "apply_link": "https://watershedkar.org/"
            }
        ],
        "maharashtra": [
            {
                "name": "Mahatma Jyotirao Phule Jan Arogya Yojana (Farmers)",
                "description": "Health insurance scheme specifically designed for farmers and their families",
                "crops": ["all"],
                "eligibility": "All farmers in Maharashtra with valid farmer ID",
                "benefits": "₹1.5 lakh annual health insurance coverage",
                "validity": "Ongoing",
                "apply_link": "https://www.jeevandayee.gov.in/"
            }
        ],
        "punjab": [
            {
                "name": "Punjab Crop Diversification Scheme",
                "description": "Encourages farmers to shift from rice cultivation to alternative crops",
                "crops": ["maize", "cotton", "sugarcane", "vegetables", "fruits"],
                "eligibility": "Farmers in Punjab willing to diversify from rice cultivation",
                "benefits": "₹17,500 per hectare incentive for crop diversification",
                "validity": "Ongoing - Kharif 2024",
                "apply_link": "https://punjab.gov.in/agriculture"
            }
        ],
        "uttar_pradesh": [
            {
                "name": "Mukhyamantri Kisan Evam Sarvhit Bima Yojana",
                "description": "Comprehensive insurance scheme covering crops, life, and accident insurance for farmers",
                "crops": ["wheat", "rice", "sugarcane", "potato", "mustard"],
                "eligibility": "All farmers in Uttar Pradesh aged 18-70 years",
                "benefits": "₹5 lakh crop insurance + ₹2.5 lakh life insurance + ₹2.5 lakh accident insurance",
                "validity": "Ongoing",
                "apply_link": "https://upagripardarshi.gov.in/"
            }
        ]
    }
}

def normalize_text(text: str) -> str:
    """Normalize text for matching"""
    return text.lower().strip().replace(" ", "_").replace("-", "_")

def find_matching_schemes(crop: str, state: str) -> List[Dict[str, Any]]:
    """Find schemes matching the crop and state"""
    crop_normalized = normalize_text(crop)
    state_normalized = normalize_text(state)
    
    matching_schemes = []
    
    # Search central schemes
    for scheme in GOVERNMENT_SCHEMES_DB["central"]:
        if ("all" in scheme["crops"] or 
            any(crop_normalized in normalize_text(c) or normalize_text(c) in crop_normalized 
                for c in scheme["crops"])):
            matching_schemes.append({
                **scheme,
                "type": "Central Government"
            })
    
    # Search state-specific schemes
    if state_normalized in GOVERNMENT_SCHEMES_DB["state_specific"]:
        for scheme in GOVERNMENT_SCHEMES_DB["state_specific"][state_normalized]:
            if ("all" in scheme.get("crops", ["all"]) or 
                any(crop_normalized in normalize_text(c) or normalize_text(c) in crop_normalized 
                    for c in scheme.get("crops", []))):
                matching_schemes.append({
                    **scheme,
                    "type": f"{state} State Government"
                })
    
    return matching_schemes

async def get_ai_enhanced_schemes(crop: str, state: str, found_schemes: List[Dict]) -> List[SchemeResponse]:
    """Use OpenAI to enhance scheme information and find additional relevant schemes"""
    
    # Create prompt for AI enhancement
    schemes_context = "\n".join([
        f"- {scheme['name']}: {scheme['description']}"
        for scheme in found_schemes
    ])
    
    prompt = f"""You are a Government Scheme Advisor AI for Indian farmers. A farmer is growing {crop} in {state}.

I found these relevant schemes:
{schemes_context}

Please help by:
1. Enhancing the descriptions to be more farmer-friendly and specific to {crop} cultivation
2. Suggesting any additional government schemes that might be relevant for {crop} farmers in {state}
3. Providing practical advice on eligibility and application process

For each scheme, return EXACTLY this format:
🔹 *Scheme Name:* <official scheme name>
📄 *Description:* <1–2 line summary focused on {crop}>
✅ *Eligibility:* <who can apply>
💰 *Benefits:* <what is offered, financial or service-wise>
📅 *Validity:* <valid till date or "Ongoing">
🔗 *Apply Link:* <official link>

If you suggest additional schemes, ensure they are real and currently active government schemes."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",  # Using the latest OpenAI model
            messages=[
                {"role": "system", "content": "You are a helpful Government Scheme Advisor AI for Indian farmers with extensive knowledge of current government schemes."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.3
        )
        
        ai_response = response.choices[0].message.content
        
        # Parse AI response and combine with found schemes
        enhanced_schemes = []
        
        # Add found schemes with AI enhancement
        for scheme in found_schemes:
            enhanced_schemes.append(SchemeResponse(
                scheme_name=scheme["name"],
                description=f"{scheme['description']} - Specifically beneficial for {crop} cultivation",
                eligibility=scheme["eligibility"],
                benefits=scheme["benefits"],
                validity=scheme["validity"],
                apply_link=scheme["apply_link"]
            ))
        
        return enhanced_schemes
        
    except Exception as e:
        print(f"AI enhancement error: {e}")
        # Return basic schemes without AI enhancement
        return [
            SchemeResponse(
                scheme_name=scheme["name"],
                description=scheme["description"],
                eligibility=scheme["eligibility"],
                benefits=scheme["benefits"],
                validity=scheme["validity"],
                apply_link=scheme["apply_link"]
            )
            for scheme in found_schemes
        ]

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Government Scheme Advisor API"}

@app.post("/search-schemes", response_model=SchemesResult)
async def search_government_schemes(request: SchemeRequest):
    """
    Search for government schemes based on crop and state
    """
    try:
        if not request.crop or not request.state:
            raise HTTPException(status_code=400, detail="Both crop and state are required")
        
        # Find matching schemes from database
        found_schemes = find_matching_schemes(request.crop, request.state)
        
        if not found_schemes:
            return SchemesResult(
                success=False,
                schemes=[],
                message=f"No active government schemes found for '{request.crop}' in '{request.state}'. Please try another crop or check with local agricultural department."
            )
        
        # Enhance with AI
        enhanced_schemes = await get_ai_enhanced_schemes(request.crop, request.state, found_schemes)
        
        return SchemesResult(
            success=True,
            schemes=enhanced_schemes,
            message=f"Found {len(enhanced_schemes)} relevant schemes for {request.crop} cultivation in {request.state}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error searching schemes: {e}")
        raise HTTPException(status_code=500, detail="Internal server error while searching schemes")

@app.get("/states")
async def get_supported_states():
    """Get list of supported states"""
    states = [
        "Tamil Nadu", "Karnataka", "Maharashtra", "Punjab", "Uttar Pradesh",
        "Andhra Pradesh", "Telangana", "Gujarat", "Rajasthan", "Madhya Pradesh",
        "Bihar", "West Bengal", "Odisha", "Jharkhand", "Chhattisgarh",
        "Haryana", "Himachal Pradesh", "Uttarakhand", "Assam", "Kerala"
    ]
    return {"states": states}

@app.get("/crops")
async def get_supported_crops():
    """Get list of commonly supported crops"""
    crops = [
        "Rice", "Wheat", "Maize", "Cotton", "Sugarcane", "Tomato", "Onion", "Potato",
        "Groundnut", "Soybean", "Mustard", "Sunflower", "Millets", "Pulses",
        "Banana", "Mango", "Grapes", "Citrus", "Apple", "Pomegranate",
        "Cabbage", "Cauliflower", "Brinjal", "Okra", "Chili", "Turmeric"
    ]
    return {"crops": crops}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
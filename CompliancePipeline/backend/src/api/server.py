#fastapi

import uuid
import logging
from fastapi import FASTAPI, HTTPException

from pydantic import BaseModel
from typing import List, Optional

#load env vars
from dotenv import load_dotenv
load_dotenv(override=True)

#initialize Telemetry
from backend.src.api.telemetry import setup_telemetry
setup_telemetry()

#import workflow graph
from backend.src.graph.workflow import app as compliance_graph

#config logging
logging.basicConfig(level=logging.INFO)
logger=logging.getLogger("api-server")

#create the fastapi app
app= FASTAPI(
    title="Brand Compliance Guard",
    description="API for auditing video content against the brand compliance rules.",
    version= "1.0.0"
)

# define data models
class AuditRequest(BaseModel):
    '''
    Defines the expected structure of incoming API request
    '''
    video_url : str

class ComplianceIssue(BaseModel):
    category: str
    severity: str
    description: str

class AuditResponse(BaseModel):
    session_id : str
    video_id :str
    status : str
    final_report : str
    compliance_results = List[ComplianceIssue]


# Define the main endpoints
@app.post("/audit", response_model = AuditResponse)
async def audit_video(request:AuditRequest):
    '''
    Main API endpoint that triggers the compliance workflow
    '''

    session_id = str(uuid.uuid4())
    video_id_short= f"vid_{session_id[:8]}"
    logger.info(f"Recieved the Audit Request : {request.video_url} (Session : {session_id}) ")

    #graph input
    initial_inputs = {
        "video_url": request.video_url,
        "video_id" : video_id_short,
        "errors" : [],
        "compliance_results": []
    }

    try:
        final_State = compliance_graph.invoke(initial_inputs)
        return AuditResponse(
            session_id=session_id,
            video_id= final_State.get("video_id"),
            status = final_State.get("final_status", "UNKNOWN"),
            final_report=final_State.get("final_report", "No Report Generated"),
            compliance_results = final_State.get("compliance_results",[])

        )
    except Exception as e:
        logger.error(f"Audit Failed : {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Workflow Execution Failed : {str(e)}"
        )
    
#healt check endpoint
@app.get("/health")
def health_check():
    return {'status': 'healthy', 'service' : 'Brand Compliance Check'}

import operator
from typing import Annotated, List, Dict, Optional, Any, TypedDict


#define schema for a single compliance result
# Error Reporting
class ComplianceIssue(TypedDict):
    category: str 
    description: str #specific detail of violation
    severity: str # CRITICAL | WARNING
    timestamp: Optional[str]  

# define the global graph state
# State that gets passed between nodes in the graph and agentic workflow
class VideoAuditState(TypedDict):
    '''
    Defines the data schema for langraph execution content
    Main container: holds all the information about the audit process
    from the initial URL to the final compliance report
    '''
    #input parameters
    video_url: str
    video_id: str

    #ingestion and extraction data
    local_file_path: Optional[str]
    video_metadata : Dict[str, Any] #{"duration": 120, "format": "mp4", resolution: "1920x1080"}
    transcript: Optional[str]
    ocr_text: List[str]

    # analysis output
    # stores the list of all the violations found by AI
    compliance_results : Annotated[List[ComplianceIssue], operator.add]

    #final deliverables
    final_status : str # PASS| FAIL
    final_report : str

    # system observability
    # errors: API timeout, system level errors
    # list of system level crashes, timeouts, and exceptions that occurred during the audit process
    errors: Annotated[List[str], operator.add]



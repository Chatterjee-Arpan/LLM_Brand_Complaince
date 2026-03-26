'''
Main execution entry point for the Compliance QA Pipeline
1. Sets up the audit request
2. Runs the AI workflow
3. Displays the final compliance report
'''

import uuid #for generating unique ids (like session tracking numbers)
import json
import logging
from pprint import pprint

from dotenv import load_dotenv
load_dotenv(override=True) #override= True to make .env values take priority over system variables

from backend.src.graph.workflow import app

logging.basicConfig(
    level = logging.INFO,
    format = '%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger("brand-guardian-runner")


def run_cli_simulation():
    '''
    Simulates the video compliance audit request
    - Creates a unique session ID
    - Prepares the video URL and metadata
    - Runs it through the AI workflow
    - Displays compliance results
    '''

    # generate the session ID
    session_id = str(uuid.uuid4()) #uuid4() generates random UUID
    logger.info(f"Starting Sudit Session : {session_id}")

    #define the initial state
    # This dictionary will contain all the input dataa for the workflow like an "intake form" for compliance audit
    initial_inputs = {
        "video_url" : "*****",
        "video_id" : f"vid_{session_id[:8]}", # "vid_"+ takes first 8 chars of session id
        "compliance_results": [], #populated by Auditor Node
        "errors" : []
    }

    print("n---------Initializing workflow..........")
    print(f"Input Payload : {json.dumps(initial_inputs, indent=2)}") #converts initial python dictionary to json

    try:
        final_state = app.invoke(initial_inputs) #json passed to the Graph
        print("\n----------Workflow execution is complete.........")
        print("\n Compliance Audit Report ==")
        print(f"Video ID : {final_state.get('video_id')}") #extract video id from final state
        print(f"Status : {final_state.get('final_status')}") # extrct PASS or FAIL status
        print("\n [VIOLATIONS DETECTED]")
        results = final_state.get('compliance_results',[])
        if results:
            for issue in results:
                #each violation is a dict with keys: severity, category, descriptio
                print(f" - [{issue.get('severity')}] [{issue.get('category')}] : [{issue.get('description')}]")
        else:
            print("No Violations Detected.......")
        print("\n[FINAL SUMMARY]")
        print(final_state.get('final_report'))

    except Exception as e:
        logger.error(f"Workflow Execution Failed : {str(e)}")
        raise e
    

if __name__ == "__main__":
    run_cli_simulation()



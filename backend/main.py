
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from pathlib import Path
import os
import uuid

load_dotenv()

from planner import create_plan
from file_tools import (
    WORKSPACE,
    safe_path,
    list_files,
    list_files_recursive,
    create_folder,
    move_file,
    create_file
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pending_plans = {}


class PlanRequest(BaseModel):
    command: str


class ExecuteRequest(BaseModel):
    plan_id: str
    approved: bool


# Validate paths and simulate operations before approval
def validate_plan(plan):

    if not isinstance(plan, dict):
        raise ValueError("Invalid plan")

    if not isinstance(plan.get("goal"), str) or not plan["goal"].strip():
        raise ValueError("Invalid plan goal")

    steps = plan.get("steps")

    if not isinstance(steps, list):
        raise ValueError("Plan steps must be a list")

    files = set()
    folders = set()

    # Read actual workspace structure
    for item in WORKSPACE.rglob("*"):
        relative = item.relative_to(WORKSPACE).as_posix()

        if item.is_dir():
            folders.add(relative)
        else:
            files.add(relative)

    allowed_actions = {
        "list_files",
        "create_folder",
        "move_file",
        "create_file"
    }

    for step in steps:

        if not isinstance(step, dict):
            raise ValueError("Invalid operation")

        action = step.get("action")

        if action not in allowed_actions:
            raise ValueError("Unsupported action")

        if not isinstance(step.get("description"), str):
            raise ValueError("Invalid operation description")

        source = step.get("source", "")
        destination = step.get("destination", "")

        # Validate supplied paths
        for path in (source, destination):

            if not isinstance(path, str):
                raise ValueError("Path must be a string")

            if path:
                if Path(path).is_absolute():
                    raise ValueError("Absolute paths are not allowed")

                if ".." in Path(path).parts:
                    raise ValueError("Parent directory access is not allowed")

                if ":" in path:
                    raise ValueError("Drive paths are not allowed")

                safe_path(path)

        if action == "list_files":

            if source and source not in folders:
                raise ValueError("Folder to list does not exist")

        elif action == "create_folder":

            if not destination:
                raise ValueError("Folder destination is required")

            parent = Path(destination).parent.as_posix()

            if parent == ".":
                parent = ""

            if parent and parent not in folders:
                raise ValueError("Parent folder does not exist")

            if destination in folders or destination in files:
                raise ValueError("Folder already exists")

            folders.add(destination)

        elif action == "create_file":

            if not destination:
                raise ValueError("File destination is required")

            parent = Path(destination).parent.as_posix()

            if parent == ".":
                parent = ""

            if parent and parent not in folders:
                raise ValueError("Parent folder does not exist")

            if destination in files or destination in folders:
                raise ValueError("File already exists")

            files.add(destination)

        elif action == "move_file":

            if not source or not destination:
                raise ValueError("Source and destination are required")

            if source not in files:
                raise ValueError(f"Source file does not exist: {source}")

            if source == destination:
                raise ValueError("Source and destination cannot be the same")

            parent = Path(destination).parent.as_posix()

            if parent == ".":
                parent = ""

            if parent and parent not in folders:
                raise ValueError("Destination folder does not exist")

            if destination in files or destination in folders:
                raise ValueError(
                    f"Destination already exists: {destination}"
                )

            files.remove(source)
            files.add(destination)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "gemini_key_loaded": bool(os.getenv("GEMINI_API_KEY"))
    }


def verify_operation(step, result):

    action = step["action"]

    if action == "list_files":
        return isinstance(result, list)

    elif action == "create_folder":
        path = safe_path(step["destination"])
        return path.is_dir()

    elif action == "move_file":
        source = safe_path(step["source"])
        destination = safe_path(step["destination"])

        return destination.is_file() and not source.exists()

    elif action == "create_file":
        path = safe_path(step["destination"])
        return path.is_file()

    return False


@app.post("/api/plan")
def generate_plan(request: PlanRequest):

    try:
        if not request.command.strip():
            raise ValueError("Command cannot be empty")

        plan = create_plan(
            request.command,
            list_files_recursive()
        )

        validate_plan(plan)

        plan_id = str(uuid.uuid4())
        pending_plans[plan_id] = plan

        return {
            "plan_id": plan_id,
            "status": "awaiting_approval",
            "plan": plan
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/execute")
def execute_plan(request: ExecuteRequest):

    plan = pending_plans.get(request.plan_id)

    if not plan:
        raise HTTPException(
            status_code=404,
            detail="Plan not found or expired"
        )

    if not request.approved:
        del pending_plans[request.plan_id]

        return {
            "status": "rejected",
            "message": "Plan rejected by user"
        }

    results = []

    try:
        # Revalidate before execution
        validate_plan(plan)

        # Handle an empty plan
        if not plan["steps"]:
            del pending_plans[request.plan_id]

            return {
                "status": "completed",
                "message": "No files need organizing. Workspace is already organized.",
                "results": []
            }

        for step in plan["steps"]:

            action = step["action"]

            if action == "list_files":
                result = list_files(step.get("source", ""))

            elif action == "create_folder":
                result = create_folder(step["destination"])

            elif action == "move_file":
                result = move_file(
                    step["source"],
                    step["destination"]
                )

            elif action == "create_file":
                result = create_file(step["destination"])

            else:
                raise ValueError("Unsupported action")

            verified = verify_operation(step, result)

            if not verified:
                raise RuntimeError(
                    f"Verification failed for action: {action}"
                )

            results.append({
                "action": action,
                "status": "success",
                "verified": True,
                "result": result
            })

        del pending_plans[request.plan_id]

        return {
            "status": "completed",
            "results": results
        }

    except Exception as e:

        pending_plans.pop(request.plan_id, None)

        return {
            "status": "failed",
            "error": str(e),
            "completed_steps": results
        }


from google import genai
import os
import json
import re
from pathlib import PurePosixPath

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def parse_json_response(text):
    if not text or not text.strip():
        raise ValueError("Gemini returned an empty response.")

    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    return json.loads(text)


def create_organization_steps(workspace_files):
    files = set()
    folders = set()

    for item in workspace_files:
        path = item.get("path")

        if not path:
            continue

        if item.get("type") == "file":
            files.add(path)

        elif item.get("type") == "folder":
            folders.add(path)

    steps = []
    created_folders = set()
    skipped = []

    for source in sorted(files):
        file_path = PurePosixPath(source)
        extension = file_path.suffix.lower().lstrip(".")

        if not extension:
            skipped.append(source)
            continue

        folder = extension
        destination = f"{folder}/{file_path.name}"

        if source == destination:
            continue

        if destination in files:
            skipped.append(source)
            continue

        if folder not in folders and folder not in created_folders:
            steps.append({
                "action": "create_folder",
                "destination": folder,
                "description": f"Create {folder} folder"
            })

            created_folders.add(folder)

        steps.append({
            "action": "move_file",
            "source": source,
            "destination": destination,
            "description": f"Move {file_path.name} into {folder} folder"
        })

    return steps, skipped


def create_plan(user_command: str, workspace_files: list):

    prompt = f"""
You are an AI desktop automation planner.

User request:
{user_command}

Workspace inventory:
{json.dumps(workspace_files, indent=2)}

Allowed actions:
- list_files
- create_folder
- move_file
- create_file

Rules:
- Only work inside demo_workspace.
- Never use absolute paths or .. in paths.
- Never delete or overwrite files.
- Never move folders.
- Use complete relative paths.
- Never move a file to its current location.
- Return valid JSON only.

Required format:
{{
    "goal": "Short description",
    "steps": []
}}
"""

    response = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=prompt
    )

    result = parse_json_response(response.output_text)

    if not isinstance(result, dict):
        raise ValueError("Gemini returned an invalid plan.")

    if not isinstance(result.get("steps"), list):
        raise ValueError("Plan steps must be a list.")

    if not isinstance(result.get("goal"), str) or not result["goal"].strip():
        raise ValueError("Plan goal is missing.")

    allowed_actions = {
        "list_files",
        "create_folder",
        "move_file",
        "create_file"
    }

    for step in result["steps"]:
        if not isinstance(step, dict):
            raise ValueError("Invalid step format.")

        if step.get("action") not in allowed_actions:
            raise ValueError("Invalid action in AI plan.")

        description = step.get("description")

        if description is not None and not isinstance(description, str):
            raise ValueError("Invalid step description.")

    # Generate deterministic organization steps.
    if re.search(r"\b(organize|sort|arrange)\b", user_command, re.IGNORECASE):

        steps, skipped = create_organization_steps(workspace_files)

        result["steps"] = steps

        if skipped:
            result["goal"] += (
                f" Skipped {len(skipped)} files due to "
                "missing extensions or destination conflicts."
            )

        elif not steps:
            result["goal"] = (
                "Workspace is already organized. No movements are needed."
            )

    return result
